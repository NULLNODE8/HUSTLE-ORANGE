"""History library: register/list/remove + corrupt-file tolerance."""
import json
import os
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "app"))
import library as library_mod  # noqa: E402


def test_add_list_remove_roundtrip():
    with tempfile.TemporaryDirectory() as d:
        lib = os.path.join(d, "library.json")
        e = library_mod.add(lib, "VIDEO_ID", "範例", 5,
                            os.path.join(d, "example.html"),
                            date="2026-12-24")
        assert e["path"] == "example.html"
        assert e["thumb"].endswith("/VIDEO_ID/hqdefault.jpg")
        library_mod.add(lib, "TESTVIDEO01", "測試", 532,
                        os.path.join(d, "test.html"), date="2026-12-24")
        items = library_mod.load(lib)
        assert [i["video_id"] for i in items] == ["TESTVIDEO01", "VIDEO_ID"]
        # re-add same path refreshes, no duplicate
        library_mod.add(lib, "TESTVIDEO01", "測試2", 530,
                        os.path.join(d, "test.html"))
        items = library_mod.load(lib)
        assert len(items) == 2 and items[0]["title"] == "測試2"
        assert library_mod.remove(lib, "VIDEO_ID") is True
        assert library_mod.remove(lib, "nope") is False
        assert len(library_mod.load(lib)) == 1


def test_corrupt_or_missing_library_is_empty():
    with tempfile.TemporaryDirectory() as d:
        lib = os.path.join(d, "library.json")
        assert library_mod.load(lib) == []
        with open(lib, "w", encoding="utf-8") as f:
            f.write("{not json")
        assert library_mod.load(lib) == []
        with open(lib, "w", encoding="utf-8") as f:
            json.dump({"items": [{"video_id": "A"}, "junk",
                                 {"video_id": "B", "path": "b.html"}]}, f)
        assert [i["video_id"] for i in library_mod.load(lib)] == ["B"]


def test_player_template_has_history_and_finalized_keys():
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "app"))
    import player_v2
    tpl = player_v2.TEMPLATE
    for key in ("archiveList", "archiveSection", "library.json",
                "smaller", "localGuide", "專注觀看", "字幕總覽",
                "歷史作品", "預覽播放", "--shadow-stage"):
        assert key in tpl, key
    # finalized: no language switch, no bilingual/subtitle toggle
    assert "langGroup" not in tpl and "bilingual" not in tpl
