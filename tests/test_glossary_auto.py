"""Auto proper-noun pre-apply: agent translates without lookup."""
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "app"))
import glossary  # noqa: E402
from core import Segment  # noqa: E402


class TestProperApply(unittest.TestCase):
    def test_player_and_team_applied(self):
        out, n = glossary.apply_proper("구마유시와 한화생명 월즈 우승")
        self.assertIn("Gumayusi", out)
        self.assertIn("Hanwha Life (HLE)", out)
        self.assertIn("世界賽", out)
        self.assertGreaterEqual(n, 3)

    def test_real_name_applied(self):
        out, _ = glossary.apply_proper("김기인 선수")
        self.assertIn("金基仁 (Kiin)", out)

    def test_everyday_not_mangled(self):
        # single-syllable everyday sources must not substring-mangle
        out, n = glossary.apply_proper("진짜 실비 합류 등장 브랜드마다")
        self.assertEqual(out, "진짜 실비 합류 등장 브랜드마다")
        self.assertEqual(n, 0)

    def test_write_todo_keeps_original(self):
        segs = [Segment(0.0, 1.0, "제카 선수 안녕하세요"),
                Segment(1.0, 2.0, "그냥 문장")]
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "x.todo.txt")
            stats = glossary.write_todo(segs, path, "x.zh.txt")
            text = open(path, encoding="utf-8").read()
        self.assertEqual(stats["glossary_applied"], 1)
        self.assertEqual(stats["glossary_lines"], 1)
        self.assertIn("Zeka 선수 안녕하세요 || 제카 선수 안녕하세요", text)
        self.assertIn("그냥 문장", text)
        self.assertIn("不要逐詞查表", text)

    def test_leftover_proper(self):
        left = glossary.leftover_proper(["Zeka 選手", "제카 선수"])
        self.assertEqual([x["source"] for x in left], ["제카"])
        self.assertEqual(glossary.leftover_proper(["Zeka 選手"]), [])


if __name__ == "__main__":
    unittest.main()
