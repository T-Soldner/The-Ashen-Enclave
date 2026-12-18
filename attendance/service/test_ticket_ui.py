import datetime as dt
import json
from types import SimpleNamespace as Obj
import unittest
from unittest.mock import AsyncMock
import zipfile

from ticket_ui import TOPIC, ticket_slug, transcript


class TicketTests(unittest.IsolatedAsyncioTestCase):
    def test_ticket_titles_keep_legacy_identity_and_make_safe_filenames(self):
        base = "TAE ticket v1 complaint 123"
        self.assertEqual(TOPIC.fullmatch(base).groups(), ("complaint", "123", None))
        title = "Training / Schedule?"
        self.assertEqual(TOPIC.fullmatch(f"{base} | {title}").groups(), ("complaint", "123", title))
        self.assertEqual(ticket_slug(title), "training-schedule")

    async def test_late_message_stops_close(self):
        from ticket_ui import ensure_current
        async def latest(limit):
            self.assertEqual(limit, 1)
            yield Obj(id=42)
        channel = Obj(history=latest)
        await ensure_current(channel,42)
        with self.assertRaisesRegex(ValueError,"history changed"):
            await ensure_current(channel,41)

    async def test_full_transcript_and_attachment(self):
        async def history(**kwargs):
            self.assertEqual(kwargs, {"limit": None, "oldest_first": True})
            for i, content in enumerate(("First message", "Reply"), 1):
                attachment = Obj(id=8, filename="notes.txt", size=4, read=AsyncMock(return_value=b"test"))
                yield Obj(id=i, author=Obj(id=3), created_at=dt.datetime.now(dt.timezone.utc),
                          type=Obj(name="default"), content=content, embeds=[], attachments=[attachment])

        channel = Obj(history=history)
        with zipfile.ZipFile(await transcript(channel, 8192)) as archive:
            messages = [json.loads(line) for line in archive.read("conversation.jsonl").splitlines()]
            self.assertEqual([m["content"] for m in messages], ["First message", "Reply"])
            self.assertEqual(archive.read(messages[1]["attachments"][0]), b"test")
            readable = archive.read("conversation.txt").decode("utf-8")
            self.assertLess(readable.index("First message"), readable.index("Reply"))
            self.assertIn("Attachment: " + messages[1]["attachments"][0], readable)
        with self.assertRaisesRegex(ValueError, "size limit"):
            await transcript(channel, 3)
