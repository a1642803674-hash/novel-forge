import tempfile
import unittest
from pathlib import Path
from scripts.book import init, scan


class BookTest(unittest.TestCase):
    def test_init(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "新书"
            init(path)
            self.assertEqual(len(list(path.glob("*.md"))), 8)
            self.assertTrue(all((path / d).is_dir() for d in ("正文", "草稿")))
            note = path / "05_进度.md"
            note.write_text("保留", encoding="utf-8")
            with self.assertRaises(FileExistsError):
                init(path)
            self.assertEqual(note.read_text(encoding="utf-8"), "保留")

    def test_repo_guard(self):
        with self.assertRaises(ValueError):
            init(Path(__file__).resolve().parents[1] / "private")

    def test_line_numbers(self):
        self.assertEqual(list(scan("门开了。\n他倒吸一口凉气。")), [(2, "套话候选", "倒吸一口凉气")])

    def test_length(self):
        self.assertFalse(list(scan("风" * 74 + "。雨")))
        self.assertEqual(list(scan("风" * 75))[0][1], "长句复听")

    def test_metaphor(self):
        self.assertEqual(list(scan("钢铁洪流")), [(1, "套话候选", "钢铁洪流")])
        self.assertFalse(list(scan("坦克一辆接一辆开过桥。")))

    def test_references(self):
        import re
        root = Path(__file__).resolve().parents[1]
        for name in ("README.md", "SKILL.md"):
            doc = (root / name).read_text(encoding="utf-8")
            for target in re.findall(r"\]\(([^)]+)\)", doc):
                if not target.startswith("https://"):
                    self.assertTrue((root / target).is_file(), target)

    def test_check_read_only(self):
        import subprocess
        import sys
        with tempfile.TemporaryDirectory() as temp:
            chapter = Path(temp) / "片段.md"
            data = "海报上写着钢铁洪流。".encode("utf-8-sig")
            chapter.write_bytes(data)
            script = Path(__file__).resolve().parents[1] / "scripts/book.py"
            result = subprocess.check_output([sys.executable, "-X", "utf8", str(script), "check", str(chapter)])
            self.assertIn("待复核 1", result.decode("utf-8"))
            self.assertEqual(data, chapter.read_bytes())
