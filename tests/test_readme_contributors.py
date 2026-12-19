import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts import update_readme_contributors as credits


def user(uid, name, commits=1):
    return {"type": "User", "id": uid, "login": name, "contributions": commits}


class ReadmeContributorTests(unittest.TestCase):
    def test_fetches_all_pages(self):
        pages = [io.BytesIO(json.dumps([user(i, f"user{i}") for i in ids]).encode())
                 for ids in (range(100), [100])]
        with patch.object(credits, "urlopen", side_effect=pages) as request:
            self.assertEqual(len(list(credits.fetch_contributors())), 101)
            self.assertTrue(request.call_args.args[0].full_url.endswith("&page=2"))

    def test_refresh_is_bilingual_stable_and_limited_to_the_markers(self):
        entries = [user(1, "alice"), user(2, "renamed"), user(3, "more", 4),
                   user(90381931, "LZH-YS1998"), user(145887958, "Zongwei9888"),
                   user(4, "Copilot"), user(5, "task[bot]"), {"type": "Bot"}]
        with tempfile.TemporaryDirectory() as directory, patch.object(credits, "fetch_contributors", return_value=entries):
            root = Path(directory)
            paths = [root / "README.md", root / "README.zh-CN.md"]
            old = credits.render([user(2, "oldname")], {})
            for path in paths:
                path.write_text(path.name + credits.START + old + credits.END + "后文", encoding="utf-8")
            self.assertEqual(credits.update(root, check=True), [p.name for p in paths])
            self.assertTrue(all(old in p.read_text(encoding="utf-8") for p in paths))
            credits.update(root, check=False)
            for path in paths:
                text = path.read_text(encoding="utf-8")
                self.assertTrue(text.startswith(path.name + credits.START))
                self.assertTrue(text.endswith(credits.END + "后文"))
                self.assertEqual(text.count("<img "), 3)
                self.assertLess(text.index("more"), text.index("renamed"))
                self.assertLess(text.index("renamed"), text.index("alice"))
            entries.reverse()
            self.assertEqual(credits.update(root, check=False), [])

    def test_incomplete_data_cannot_erase_a_credit(self):
        with self.assertRaisesRegex(ValueError, "123"):
            credits.render([user(1, "someone")], {123: 0})

    def test_invalid_second_readme_leaves_first_untouched(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            first = root / "README.md"
            first.write_text(credits.START + credits.END, encoding="utf-8")
            (root / "README.zh-CN.md").write_text(credits.START, encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "README.zh-CN.md"):
                credits.update(root, check=False)
            self.assertEqual(first.read_text(encoding="utf-8"), credits.START + credits.END)
