import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "app"))
from core import is_noise, merge_samples, normalize, srt_time  # noqa: E402


def test_normalize_and_noise():
    assert normalize("  Speaker:  마음껏  누려보고 ") == "Speaker: 마음껏 누려보고"
    assert is_noise("")
    assert is_noise("→")
    assert is_noise("I")
    assert not is_noise("좋은 생각입니다")


def test_merge_votes_and_flicker():
    samples = [
        (0.0, "dialogue", "Speaker: 마음껏 누려보고 가도록 하겠습니다"),
        (0.5, "dialogue", "Speaker:마음것누려보고가도록하겠습니다"),
        (1.0, "dialogue", "Speaker: 마음껏 누려보고 가도록 하겠습니다"),
        (1.5, "dialogue", ""),
        (2.0, "dialogue", "좋은 생각입니다"),
        (2.5, "dialogue", "좋은 생각입니다"),
        (3.0, "dialogue", "깜빡"),
    ]
    segs = merge_samples(samples, interval=0.5)
    assert len(segs) == 2
    assert segs[0].start == 0.0 and segs[0].end == 1.5
    assert "마음껏" in segs[0].text
    assert segs[1].text == "좋은 생각입니다"


def test_srt_time():
    assert srt_time(65.25) == "00:01:05,250"
    assert srt_time(3661.0) == "01:01:01,000"
