"""Self-written downloader: format picking + id parsing (no network)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "app"))
import download as dl  # noqa: E402


def _fmt(itag, height, fps=30, mime="video/mp4", bitrate=1000,
         audio=None, url="https://example.invalid/v"):
    f = {"itag": itag, "height": height, "fps": fps, "mimeType": mime,
         "bitrate": bitrate, "url": url}
    if audio:
        f["audioQuality"] = audio
    return f


def test_pick_prefers_height_tier_then_smallest():
    fmts = [_fmt(135, 480, bitrate=800), _fmt(244, 480, bitrate=400,
            mime="video/webm"), _fmt(134, 360, bitrate=200)]
    assert dl.pick_format(fmts, 480)["itag"] == 244


def test_pick_respects_height_cap_and_fps():
    fmts = [_fmt(136, 720), _fmt(135, 480, fps=60, bitrate=300),
            _fmt(244, 480, fps=30, bitrate=900, mime="video/webm")]
    assert dl.pick_format(fmts, 480)["itag"] == 244


def test_pick_video_only_over_muxed():
    fmts = [_fmt(18, 360, bitrate=300, audio="AUDIO_QUALITY_LOW"),
            _fmt(134, 360, bitrate=900)]
    assert dl.pick_format(fmts, 480)["itag"] == 134


def test_pick_none_without_plain_url():
    fmts = [{"itag": 135, "height": 480, "mimeType": "video/mp4",
             "signatureCipher": "s=abc"}]
    assert dl.pick_format(fmts, 480) is None


def test_video_id_parsing():
    assert dl.video_id_from_url(
        "https://youtu.be/VIDEO_ID123?si=x") == "VIDEO_ID123"
    assert dl.video_id_from_url(
        "https://www.youtube.com/watch?v=VIDEO_ID123") == "VIDEO_ID123"
    assert dl.video_id_from_url(
        "https://www.youtube.com/shorts/VIDEO_ID123") == "VIDEO_ID123"
    try:
        dl.video_id_from_url("https://example.com/nope")
        raise AssertionError("should have raised")
    except dl.DownloadError:
        pass


# ------------------------------------------------------- fallback chain
# Fixture-free like the rest of the suite: tempfile + manual restore.
import tempfile  # noqa: E402


def _chain(calls, behaviors):
    """Fake chain: behaviors maps method -> 'ok' or error message."""
    chain = []
    for name in dl.METHODS:
        def make(name=name):
            def fn(url, out, height=480, section=None,
                   no_check_certificates=False):
                calls.append(name)
                if behaviors[name] == "ok":
                    with open(out, "wb") as f:
                        f.write(b"video")
                    return out
                raise dl.DownloadError(behaviors[name])
            return fn
        chain.append((name, make()))
    return chain


URL = "https://youtu.be/VIDEO_ID123"


def _run_chain(behaviors):
    calls = []
    with tempfile.TemporaryDirectory() as d:
        out = os.path.join(d, "v.mp4")
        try:
            report = dl.download_with_report(
                URL, out, _chain=_chain(calls, behaviors))
            return calls, report, None
        except dl.DownloadError as e:
            return calls, None, e


def test_chain_mainline_success_skips_fallbacks():
    calls, report, err = _run_chain(
        {"innertube": "ok", "yt-dlp": "ok", "browser": "ok"})
    assert err is None and calls == ["innertube"]
    assert report["method"] == "innertube"
    assert report["attempts"] == [
        {"method": "innertube", "ok": True, "error": None}]


def test_chain_mainline_fail_falls_to_ytdlp():
    calls, report, err = _run_chain(
        {"innertube": "stream download HTTP 403",
         "yt-dlp": "ok", "browser": "ok"})
    assert err is None and calls == ["innertube", "yt-dlp"]
    assert report["method"] == "yt-dlp"
    assert report["attempts"][0]["ok"] is False
    assert "403" in report["attempts"][0]["error"]


def test_chain_ytdlp_missing_falls_to_browser():
    calls, report, err = _run_chain(
        {"innertube": "LOGIN_REQUIRED",
         "yt-dlp": "yt-dlp not installed", "browser": "ok"})
    assert err is None
    assert calls == ["innertube", "yt-dlp", "browser"]
    assert report["method"] == "browser"


def test_chain_all_fail_reports_every_reason():
    calls, report, err = _run_chain(
        {"innertube": "reason-one", "yt-dlp": "reason-two",
         "browser": "reason-three"})
    assert report is None
    assert calls == ["innertube", "yt-dlp", "browser"]
    for reason in ("reason-one", "reason-two", "reason-three"):
        assert reason in str(err)
    assert [a["method"] for a in err.attempts] == list(dl.METHODS)
    assert all(not a["ok"] for a in err.attempts)


def test_chain_bad_url_fails_before_any_method():
    calls = []
    with tempfile.TemporaryDirectory() as d:
        try:
            dl.download_with_report(
                "https://example.com/nope", os.path.join(d, "v.mp4"),
                _chain=_chain(calls, {m: "ok" for m in dl.METHODS}))
            raise AssertionError("should have raised")
        except dl.DownloadError:
            assert calls == []


def test_ytdlp_method_reports_not_installed():
    orig = dl.find_ytdlp
    dl.find_ytdlp = lambda: None
    try:
        with tempfile.TemporaryDirectory() as d:
            try:
                dl._download_ytdlp(URL, os.path.join(d, "v.mp4"))
                raise AssertionError("should have raised")
            except dl.DownloadError as e:
                assert "not installed" in str(e)
    finally:
        dl.find_ytdlp = orig


def test_browser_method_reports_no_browser():
    orig = dl.find_browser
    dl.find_browser = lambda: None
    try:
        with tempfile.TemporaryDirectory() as d:
            try:
                dl._download_browser(URL, os.path.join(d, "v.mp4"))
                raise AssertionError("should have raised")
            except dl.DownloadError as e:
                assert "no system Chrome/Chromium" in str(e)
    finally:
        dl.find_browser = orig


def test_format_selector_conditions():
    sel = dl.format_selector(480)
    assert "height<=480" in sel and "fps<=30" in sel
    assert sel.startswith("bv*")          # video-only first
    assert "ext=mp4" in sel


def test_pick_stream_url_prefers_480_video_only_mp4():
    streams = {136: "u720", 244: "u480webm", 135: "u480mp4",
               18: "u360muxed", 999: "unknown"}
    itag, url, info = dl.pick_stream_url(streams, 480)
    assert (itag, url) == (135, "u480mp4")
    assert info[0] == 480 and info[3] is True


def test_pick_stream_url_none_when_unknown_only():
    assert dl.pick_stream_url({999: "u"}, 480) is None
    assert dl.pick_stream_url({}, 480) is None


def test_clean_stream_url_strips_request_params():
    url = ("https://rr1.googlevideo.com/videoplayback?expire=1&itag=135"
           "&range=0-100&sq=3&rbuf=9&sig=abc")
    cleaned = dl.clean_stream_url(url)
    assert "range=" not in cleaned and "sq=" not in cleaned
    assert "itag=135" in cleaned and "sig=abc" in cleaned


def test_find_browser_env_override():
    orig = os.environ.get("HUSTLE_ORANGE_BROWSER")
    try:
        with tempfile.TemporaryDirectory() as d:
            fake = os.path.join(d, "chrome")
            open(fake, "w").close()
            os.environ["HUSTLE_ORANGE_BROWSER"] = fake
            assert dl.find_browser() == fake
            os.environ["HUSTLE_ORANGE_BROWSER"] = os.path.join(d, "nope")
            assert dl.find_browser() is None
    finally:
        if orig is None:
            os.environ.pop("HUSTLE_ORANGE_BROWSER", None)
        else:
            os.environ["HUSTLE_ORANGE_BROWSER"] = orig


def test_doctor_fallbacks_optional_and_not_in_setup_plan():
    import doctor as doctor_mod
    with tempfile.TemporaryDirectory() as d:
        checks = {c["name"]: c for c in doctor_mod.check(d)}
        for name in ("fallback:yt-dlp", "fallback:browser"):
            assert name in checks
            assert checks[name]["optional"] is True
            assert checks[name]["ok"] is True   # never blocks mainline
            assert isinstance(checks[name]["available"], bool)
        plan = " ".join(doctor_mod.setup_plan(d))
        assert "yt-dlp" not in plan and "browser" not in plan.lower()


def test_innertube_stream_403_falls_to_next_client():
    # Regression 2026-12-26: ANDROID/IOS list formats but their
    # stream URLs 403 on deep ranges (PO-token gate); method 1 must
    # try the next client instead of failing outright.
    tried = []
    orig_candidates, orig_stream = dl.resolve_candidates, dl._stream
    dl.resolve_candidates = lambda *a, **k: ([
        (_fmt(397, 480, url="https://example.invalid/a"), "ANDROID", "t"),
        (_fmt(244, 480, mime="video/webm",
              url="https://example.invalid/v"), "VISIONOS", "t"),
    ], [])
    def fake_stream(url, out, ua, no_check, expected):
        tried.append(url)
        if url.endswith("/a"):
            raise dl.DownloadError("stream download HTTP 403")
        with open(out, "wb") as f:
            f.write(b"video")
    dl._stream = fake_stream
    dl._remux_to_mp4 = lambda path: None
    try:
        with tempfile.TemporaryDirectory() as d:
            out = os.path.join(d, "v.mp4")
            assert dl._download_innertube(URL, out) == out
            assert os.path.getsize(out) == 5
    finally:
        dl.resolve_candidates, dl._stream = orig_candidates, orig_stream
    assert tried == ["https://example.invalid/a",
                     "https://example.invalid/v"]
