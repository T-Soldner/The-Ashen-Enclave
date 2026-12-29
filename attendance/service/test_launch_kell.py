from copy import deepcopy
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import clan_tracker
import clan_training as policy
from collector import connect
from discord_store import Store
import launch_kell as kell
import personnel_sheets as sheets
from test_personnel import FakeRoles, roster_values


class LaunchTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        path = self.root / "data/attendance.sqlite3"
        self.db = connect(path)
        self.addCleanup(self.db.close)
        Store(path)
        self.roles = FakeRoles()
        self.roles.people = {}
        self.roster = roster_values()
        self.groups = [clan_tracker.HEADERS]
        self.google = SimpleNamespace(writable=True, session=SimpleNamespace(post=self.post))
        self.posts = 0
        self.tracker = [sheets.HEADERS]
        for i, name in enumerate(kell.FOUNDERS):
            uid = str(i + 100)
            self.roles.people[uid] = dict(id=uid, name=name, bot=False, roles={policy.HOUSE,policy.FREELANCER,999})
            self.roster[3+i][13] = name
            self.groups.append([name, "Freelancers"])
            self.db.execute("INSERT INTO members(steam_id,discord_id) VALUES (?,?)", (uid,uid))
            self.db.execute("INSERT INTO sheet_bindings VALUES (?,?,?,0)", (uid,i,name))
            if name != "[FD] Dorus":
                self.db.execute("INSERT INTO training_records VALUES (?,?,?,'[]','[]',1,'100','time')",
                                (str(kell.GUILD_ID),uid,name))
        self.db.commit()
        metadata = {"sheets":[{"properties":{"sheetId":id_, "title":title, "gridProperties":{"rowCount":1000}}}
                              for id_,title in [(sheets.ROSTER_ID,"Unit Roster"),(sheets.TRAINING_ID,sheets.TRAINING_TITLE)]]}
        self.enterContext(patch.object(sheets, "get_json", return_value=metadata))
        self.enterContext(patch.object(sheets, "read", side_effect=lambda _, ref: deepcopy(
            self.roster if "Unit Roster" in ref else self.tracker)))
        self.enterContext(patch.object(clan_tracker, "read_groups", side_effect=lambda _: ("",deepcopy(self.groups))))
        self.enterContext(patch("builtins.print"))
        initial = sheets.prepare(self.db, self.google, kell.GUILD_ID, list(self.roles.people.values()))
        self.tracker = initial[1]["after"]
        for r in range(12,20):
            del initial[0]["before"][f"{r},8"]
        for plan in initial[:2]:
            old = plan["before"] if plan["kind"] == "roster" else self.tracker
            self.db.execute("INSERT INTO personnel_sheet_state VALUES (?,'complete',?)",
                            (plan["kind"], json.dumps({"after":old})))
        self.db.commit()

    def post(self, url, *, json, **kwargs):
        self.posts += 1
        for request in json["requests"]:
            cells = request.get("updateCells")
            if not cells:
                continue
            if "start" in cells:
                pos = cells["start"]
                rows = self.roster if pos["sheetId"] == sheets.ROSTER_ID else self.groups
                rows[pos["rowIndex"]][pos["columnIndex"]] = cells["rows"][0]["values"][0]["userEnteredValue"]["stringValue"]
            else:
                self.assertEqual(cells["range"]["sheetId"], sheets.TRAINING_ID)
                self.tracker = [[next(iter(c["userEnteredValue"].values())) for c in r["values"]] for r in cells["rows"]]
        return SimpleNamespace(status_code=200)

    async def run_command(self, answer="ACTIVATE KELL"):
        with patch("builtins.input", side_effect=answer if callable(answer) else None, return_value=answer):
            await kell.launch(self.root, self.google, self.roles)

    async def test_launch_and_no_repeat(self):
        await self.run_command()
        self.assertEqual(self.roles.calls, 8)
        self.assertEqual(self.posts, 1)
        self.assertEqual([r[7] for r in self.roster[11:19]], [*kell.FOUNDERS,"",""])
        self.assertTrue(all(not r[13] for r in self.roster[3:44]))
        self.assertEqual([r[1] for r in self.groups[1:]], ["Clan Kell"]*6)
        self.assertEqual([r[1] for r in self.tracker[1:]], ["Kell"]*5)
        for m in self.roles.people.values():
            officer = kell.FOUNDERS[m["name"]]
            self.assertEqual(m["roles"], {policy.HOUSE,999,kell.KELL["role"]} | ({officer} if officer else set()))
        self.assertEqual(self.db.execute("SELECT COUNT(*) FROM clan_training_audit").fetchone()[0],8)
        self.assertEqual(len(list((self.root/"backups").glob("*.sqlite3"))),1)
        with self.assertRaisesRegex(ValueError,"empty"):
            await self.run_command()
        self.assertEqual(self.roles.calls, 8)

    async def test_cancel_then_changed_preview(self):
        await self.run_command("")
        def change(_):
            self.roles.people["101"]["roles"].add(123)
            return "ACTIVATE KELL"
        with self.assertRaisesRegex(ValueError,"Preview expired or changed"):
            await self.run_command(change)
        self.assertEqual((self.posts,self.roles.calls),(0,0))
        self.assertFalse((self.root/"backups").exists())
        self.assertEqual(self.db.execute("SELECT COUNT(*) FROM clan_transfers").fetchone()[0],0)

    async def test_identity_permissions_and_open_request(self):
        self.roles.admin = False
        with self.assertRaisesRegex(ValueError,"administrator"):
            await self.run_command()
        self.roles.admin = True
        self.roles.people["105"]["name"] = "Wrong account"
        with self.assertRaisesRegex(ValueError,"active link"):
            await self.run_command()
        self.roles.people["105"]["name"] = "[FD] Hawkwood"
        self.roles.people["104"]["roles"].add(policy.SECOND)
        with self.assertRaisesRegex(ValueError,"eligible"):
            await self.run_command()
        self.roles.people["104"]["roles"].remove(policy.SECOND)
        policy.submit_clan(self.db, "app", str(kell.GUILD_ID), "100", "rook", "Test application")
        with self.assertRaisesRegex(ValueError,"applications"):
            await self.run_command()
        self.assertEqual(self.roles.calls,0)

    async def test_refuses_occupied_seat_and_unrelated_sheet_edits(self):
        for r,c in [(11,7),(11,1),(3,13)]:
            old = self.roster[r][c]
            self.roster[r][c] = "Manually changed"
            with self.assertRaisesRegex(ValueError,"manually changed"):
                await self.run_command()
            self.roster[r][c] = old
        self.groups[2][1] = "Clan Rook"
        with self.assertRaisesRegex(ValueError,"Operations Tracker"):
            await self.run_command()
        self.assertEqual(self.roles.calls,0)

    async def test_uncertain_transfer_stops_before_officers_or_sheets(self):
        self.roles.fail_after = True
        with self.assertRaisesRegex(ValueError,"Response lost"):
            await self.run_command()
        self.assertEqual((self.posts,self.roles.calls),(0,1))
        self.assertEqual(self.db.execute("SELECT state FROM clan_transfers").fetchall(), [("uncertain",)])
