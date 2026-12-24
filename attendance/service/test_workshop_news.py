import tempfile
import unittest
from pathlib import Path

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
