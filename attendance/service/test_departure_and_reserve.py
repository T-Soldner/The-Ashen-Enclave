import ast
import sqlite3
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock

from clan_training import FREELANCER
from membership import initialize, request_reserve_return, reserve_record, set_reserve
from promotions import RANKS
from reserve_preview import preview


class DepartureTests(unittest.IsolatedAsyncioTestCase):
    async def test_linked_and_unlinked_departures(self):
        tree = ast.parse(Path(__file__).with_name("discord_bot.py").read_text(encoding="utf-8"))
        handler = next(n for n in ast.walk(tree) if isinstance(n, ast.AsyncFunctionDef)
                       and n.name == "on_raw_member_remove")
        for linked_name in ("Linked Member", None):
            send = AsyncMock()
            view = Mock()
            context = dict(
                enable_roster_scan=True, bot_spam_channel_id=2, guild_id=1,
                asyncio=SimpleNamespace(to_thread=AsyncMock(return_value=linked_name)),
                store=SimpleNamespace(run=Mock()),
                transport=SimpleNamespace(channels={"recap-preview": SimpleNamespace(send=send)}),
                discord=SimpleNamespace(
                    utils=SimpleNamespace(escape_markdown=str),
                    AllowedMentions=SimpleNamespace(none=lambda: "no mentions"),
                    ui=SimpleNamespace(View=lambda **_: view)),
                DepartureArchiveButton=lambda uid: uid)
            exec(compile(ast.Module(body=[handler], type_ignores=[]), "<departure>", "exec"), context)
            event = SimpleNamespace(guild_id=1, user=SimpleNamespace(id=3))
            await context["on_raw_member_remove"](None, event)
            send.assert_awaited_once()
            self.assertEqual(send.call_args.kwargs["allowed_mentions"], "no mentions")
            self.assertEqual("view" in send.call_args.kwargs, linked_name is not None)
            event.guild_id = 99
            await context["on_raw_member_remove"](None, event)
            send.assert_awaited_once()


class ReserveTests(unittest.TestCase):
    def test_request_does_not_reactivate_attendance(self):
        db = sqlite3.connect(":memory:")
        self.addCleanup(db.close)
        initialize(db)
        db.executescript("""
            CREATE TABLE members(discord_id TEXT PRIMARY KEY, active INTEGER, tracking_since TEXT);
            INSERT INTO members VALUES ('1',1,'2026-11-07');
        """)
        rank = RANKS[0]["role"]
        set_reserve(db, 1, rank)
        self.assertTrue(request_reserve_return(db, 1))
        self.assertFalse(request_reserve_return(db, 1))
        self.assertEqual(reserve_record(db, 1), (rank, 1))
        self.assertEqual(db.execute("SELECT active FROM members").fetchone(), (0,))
        set_reserve(db, 1, rank, "2026-12-06")
        self.assertIsNone(reserve_record(db, 1))
        self.assertEqual(db.execute("SELECT active,tracking_since FROM members").fetchone(),
                         (1, "2026-12-06"))

    def test_finalization_rank_and_confirmed_misses(self):
        db = sqlite3.connect(":memory:")
        self.addCleanup(db.close)
        db.executescript("""
            CREATE TABLE finalized_operations(guild_id TEXT, operation TEXT);
            CREATE TABLE operation_credits(guild_id TEXT, discord_id TEXT, operation TEXT, status TEXT);
            CREATE TABLE loa_messages(member_id TEXT, start_date TEXT, end_date TEXT, status TEXT);
        """)
        role = RANKS[0]["role"]
        members = [(1, "Unassigned", {role}), (2, "Liaison", set()),
                   (3, "Confirmed", {role, FREELANCER}), (4, "Review", {role, FREELANCER})]
        self.assertEqual(preview(db, 1, members), [])
        ops = ("2026-11-14:main", "2026-11-21:main", "2026-11-28:main", "2026-12-05:main")
        db.executemany("INSERT INTO finalized_operations VALUES ('1',?)", [(op,) for op in ops])
        db.executemany("INSERT INTO operation_credits VALUES ('1',?,?,?)",
                       [(uid, op, "review" if uid == "4" and op == ops[0] else "missed")
                        for uid in ("3", "4") for op in ops])
        self.assertEqual([row[0] for row in preview(db, 1, members)], ["3"])
        db.execute("INSERT INTO loa_messages VALUES ('3','2026-12-05','2026-12-05','pending')")
        self.assertEqual(preview(db, 1, members), [])
        db.execute("UPDATE loa_messages SET status='accepted'")
        self.assertEqual(preview(db, 1, members), [])
