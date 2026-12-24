"""TM 邏輯：正規化、入庫去重、完全/相似命中、todo 填譯文、壞檔容錯。"""
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "app"))
import glossary  # noqa: E402
import tm  # noqa: E402
from core import Segment  # noqa: E402


class TmTest(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.path = os.path.join(self.dir, "tm.json")

    def test_normalize_ignores_space_punct(self):
        self.assertEqual(tm.normalize("안녕하세요, 제카 선수!"),
                         tm.normalize("안녕하세요제카선수"))

    def test_add_and_exact_lookup(self):
        r = tm.add_pairs([("안녕하세요 제카 선수", "Zeka 選手你好"),
                          ("", "空"), ("짧", "")], source="v1",
                         path=self.path)
        self.assertEqual((r["added"], r["skipped"], r["total"]), (1, 2, 1))
        hit = tm.lookup("안녕하세요, 제카 선수!", path=self.path)
        self.assertEqual(hit["kind"], "exact")
        self.assertEqual(hit["zh"], "Zeka 選手你好")

    def test_reingest_updates_and_counts(self):
        tm.add_pairs([("우승 축하합니다", "恭喜奪冠")], path=self.path)
        r = tm.add_pairs([("우승 축하합니다", "恭喜拿下冠軍")],
                         source="v2", path=self.path)
        self.assertEqual((r["added"], r["updated"], r["total"]), (0, 1, 1))
        e = list(tm.load(self.path).values())[0]
        self.assertEqual((e["zh"], e["count"], e["source"]),
                         ("恭喜拿下冠軍", 2, "v2"))

    def test_fuzzy_lookup_and_miss(self):
        tm.add_pairs([("오늘 경기 정말 재미있었어요", "今天比賽真的很有趣")],
                     path=self.path)
        hit = tm.lookup("오늘 경기 정말 재미있었어", path=self.path)
        self.assertEqual(hit["kind"], "fuzzy")
        self.assertGreaterEqual(hit["score"], tm.FUZZY_THRESHOLD)
        self.assertIsNone(tm.lookup("완전히 다른 문장입니다 여러분",
                                    path=self.path))

    def test_corrupt_file_is_empty_not_crash(self):
        with open(self.path, "w", encoding="utf-8") as f:
            f.write("{broken")
        self.assertEqual(tm.load(self.path), {})
        self.assertIsNone(tm.lookup("안녕하세요 여러분", path=self.path))

    def test_write_todo_fills_exact_and_draft(self):
        tm.add_pairs([("안녕하세요 제카 선수", "Zeka 選手你好")],
                     path=self.path)
        segs = [Segment(0, 1, "안녕하세요, 제카 선수!"),
                Segment(1, 2, "오늘은 워크숍 첫날입니다")]
        todo = os.path.join(self.dir, "x.todo.txt")
        draft = os.path.join(self.dir, "x.zh.draft.txt")
        out = glossary.write_todo(segs, todo, "x.zh.txt",
                                  tm_path=self.path, draft_path=draft)
        self.assertEqual((out["tm_exact"], out["tm_total"]), (1, 2))
        text = open(todo, encoding="utf-8").read()
        self.assertIn("命中 1/2", text)
        self.assertIn("[TM] Zeka 選手你好", text)
        self.assertEqual(open(draft, encoding="utf-8").read()
                         .splitlines(), ["Zeka 選手你好", ""])


if __name__ == "__main__":
    unittest.main()
