import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "app"))
from core import Segment  # noqa: E402
from mount import AlignmentError, validate_alignment  # noqa: E402


def seg(text):
    return Segment(start=0.0, end=1.0, text=text)


SEGS = [seg("cY"), seg("안녕하세요 제카 선수"), seg("좋은 생각입니다")]


def test_aligned_ok():
    validate_alignment(SEGS, ["", "你好選手", "好想法"])


def test_count_mismatch_reports_diff():
    try:
        validate_alignment(SEGS, ["", "", "你好", "好想法"])
        raise AssertionError("should have raised")
    except AlignmentError as e:
        assert "多了 1 行" in str(e)


def test_shifted_file_rejected():
    # extra blank at head, last line dropped: count matches, content shifted
    try:
        validate_alignment(SEGS, ["", "", "你好選手"])
        raise AssertionError("should have raised")
    except AlignmentError as e:
        assert "錯位" in str(e) or "空的" in str(e)


def test_blank_real_needs_allow_blank():
    try:
        validate_alignment(SEGS, ["", "", "好想法"])
        raise AssertionError("should have raised")
    except AlignmentError:
        pass
    validate_alignment(SEGS, ["", "", "好想法"], allow_blank=True)
