import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, call, patch
from urllib.error import HTTPError

import workshop_news as news


class WorkshopNewsTests(unittest.TestCase):
    def test_only_new_releases_oldest_first(self):
        page = "".join(f'<p id="123">The Ashen Enclave AUX | v{v}<br><br>- A &amp; B</p>'
                       for v in ("1.3.7.0", "1.3.6.15", "1.3.6.14", "1.3.6.9"))
        self.assertEqual(news.releases(page), [
            ((1, 3, 6, 15), "- A & B"), ((1, 3, 7, 0), "- A & B")])

    def test_restart_skips_uncertain_and_completed_sends(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "test.db"
            self.assertTrue(news.record(path, "1.3.7.0"))
            self.assertFalse(news.record(path, "1.3.7.0"))
            news.record(path, "1.3.7.0", 123)
            self.assertFalse(news.record(path, "1.3.7.0"))

    def test_long_notes_link_instead_of_truncating(self):
        text = news.message("1.3.7.0", "x" * 2000)
        self.assertIn(news.URL, text)
        self.assertLessEqual(len(text), 2000)

    def test_retry_after_dates_and_invalid_headers(self):
        with patch.object(news, "datetime") as clock:
            clock.now.return_value = datetime(2026, 12, 28, 14, 0, tzinfo=timezone.utc)
            self.assertEqual(news._retry_after_seconds("Mon, 28 Dec 2026 14:30:00 GMT"), 1800)
            self.assertEqual(news._retry_after_seconds("Mon, 28 Dec 2026 13:30:00 GMT"), 0)
        for value in (None, "", "not a date", "-1"):
            self.assertEqual(news._retry_after_seconds(value), 0)
        self.assertEqual(news._retry_after_seconds("999999999999999999"), 86400)


class WorkshopPollingTests(unittest.IsolatedAsyncioTestCase):
    async def run_watch(self, polls, send_error=None):
        client = MagicMock()
        client.wait_until_ready = AsyncMock()
        client.is_closed.side_effect = [False] * len(polls) + [True]
        channel = client.get_channel.return_value
        channel.guild.id = 1
        channel.send = AsyncMock(return_value=MagicMock(id=123), side_effect=send_error)
        with tempfile.TemporaryDirectory() as folder, patch.object(news, "fetch", side_effect=polls), \
                patch.object(news.asyncio, "sleep", new_callable=AsyncMock) as sleep:
            await news.watch(client, Path(folder) / "test.db", 1, 2)
        return [args.args[0] for args in sleep.await_args_list], channel.send.await_args_list

    async def test_backoff_caps_and_resets_on_success_without_reposting(self):
        limited = [HTTPError(news.URL, 429, "Too Many Requests", {}, None) for _ in range(6)]
        release = [((1, 3, 6, 16), "- Fixed armor.")]
        delays, sends = await self.run_watch([*limited[:5], release, limited[5], release])
        self.assertEqual(delays, [600, 1200, 2400, 3600, 3600, 300, 600, 300])
        self.assertEqual(sends, [call(news.message("1.3.6.16", "- Fixed armor."))])

    async def test_retry_after_can_extend_but_not_shorten_backoff(self):
        polls = [HTTPError(news.URL, 429, "Limited", {"Retry-After": value}, None)
                 for value in ("7200", "30", "invalid")]
        delays, sends = await self.run_watch([*polls, []])
        self.assertEqual(delays, [7200, 1200, 2400, 300])
        self.assertFalse(sends)

    async def test_unrelated_errors_do_not_trigger_steam_backoff(self):
        release = [((1, 3, 6, 16), "- Fixed armor.")]
        delays, sends = await self.run_watch(
            [HTTPError(news.URL, 503, "Unavailable", {}, None), release, release],
            send_error=HTTPError("https://discord.com", 429, "Limited", {}, None))
        self.assertEqual(delays, [300, 300, 300])
        self.assertEqual(len(sends), 1)
