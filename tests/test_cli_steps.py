"""New CLI steps: serve / doctor / calibrate / glossary / player.

Run without pytest: python -m tests via the runner in README, or any
test function directly. No network, no OCR model.
"""
import json
import os
import socket
import sys
import tempfile
import threading
import urllib.error
import urllib.request

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "app"))
import calibrate as calibrate_mod  # noqa: E402
import doctor as doctor_mod  # noqa: E402
import glossary as glossary_mod  # noqa: E402
import serve as serve_mod  # noqa: E402


def _get(url):
    try:
        with urllib.request.urlopen(url, timeout=5) as r:
            return r.status, r.read().decode()
    except urllib.error.HTTPError as e:
        return e.code, ""


def test_serve_serves_player_and_blocks_traversal():
    with tempfile.TemporaryDirectory() as d:
        page = os.path.join(d, "player.html")
        with open(page, "w", encoding="utf-8") as f:
            f.write("<html>player</html>")
        httpd, url = serve_mod.make_server(page, port=0)
        # port=0 asks OS for a free port; walk-up logic tested separately
        port = httpd.server_address[1]
        t = threading.Thread(target=httpd.serve_forever, daemon=True)
        t.start()
        try:
            status, body = _get(f"http://127.0.0.1:{port}/player.html")
            assert status == 200 and "player" in body
            status, _ = _get(f"http://127.0.0.1:{port}/%2e%2e%2fsecret.txt")
            assert status == 404
            status, _ = _get(f"http://127.0.0.1:{port}/sub/")
            assert status in (403, 404)
        finally:
            httpd.shutdown()
            httpd.server_close()


def test_serve_walks_up_when_port_occupied():
    with tempfile.TemporaryDirectory() as d:
        page = os.path.join(d, "player.html")
        with open(page, "w", encoding="utf-8") as f:
            f.write("x")
        blocker = socket.socket()
        blocker.bind(("127.0.0.1", 0))
        blocker.listen(1)
        taken = blocker.getsockname()[1]
        try:
            httpd, url = serve_mod.make_server(page, port=taken)
            try:
                assert httpd.server_address[1] != taken
                assert f":{httpd.server_address[1]}/" in url
            finally:
                httpd.server_close()
        finally:
            blocker.close()


def test_serve_missing_file():
    try:
        serve_mod.make_server("/nonexistent/player.html")
        raise AssertionError("should have raised")
    except FileNotFoundError:
        pass


def test_doctor_reports_missing_on_empty_root():
    with tempfile.TemporaryDirectory() as d:
        checks = {c["name"]: c for c in doctor_mod.check(d)}
        assert checks["python"]["ok"]
        assert not checks["venv"]["ok"]
        assert checks["venv"]["fix"]
        plan = doctor_mod.setup_plan(d)
        assert any(".venv" in p for p in plan)
        result = doctor_mod.setup(d, dry_run=True)
        assert result["actions"] and not result["ok"]


def test_parse_strips():
    strips = calibrate_mod.parse_strips(
        "dialogue:0.15,0.845,0.70,0.12;caption:0.15,0.775,0.70,0.075")
    assert strips[0] == ("dialogue", 0.15, 0.845, 0.70, 0.12)
    for bad in ["dialogue:0.15,0.845", "dialogue:2,0,0.5,0.5", ""]:
        try:
            calibrate_mod.parse_strips(bad)
            raise AssertionError(f"should reject {bad!r}")
        except ValueError:
            pass


def test_glossary_list_search_apply():
    tables = glossary_mod.list_tables()
    assert len(tables) == 4 and all(t["exists"] for t in tables)
    assert sum(t["entries"] for t in tables) > 600
    hits = glossary_mod.search("페이커")
    assert any(h["target"] == "Faker" for h in hits)
    fixed, n = glossary_mod.apply_text("페이커 선수와 한타")
    assert n >= 2 and "Faker" in fixed and "gank" not in fixed


def test_cli_player_and_glossary_via_main(capsys=None):
    import cli
    with tempfile.TemporaryDirectory() as d:
        ko = os.path.join(d, "ko.srt")
        zh = os.path.join(d, "zh.srt")
        out = os.path.join(d, "player.html")
        with open(ko, "w", encoding="utf-8") as f:
            f.write("1\n00:00:01,000 --> 00:00:03,000\n안녕\n")
        with open(zh, "w", encoding="utf-8") as f:
            f.write("1\n00:00:01,000 --> 00:00:03,000\n你好\n")
        cli.main(["player", "--ko-srt", ko, "--zh-srt", zh,
                  "--video-id", "VIDEO_ID", "--out", out, "--json"])
        page = open(out, encoding="utf-8").read()
        assert "localGuide" in page and "cli.py serve" in page
        cli.main(["verify", "--player", out, "--json"])
        cli.main(["glossary", "list", "--json"])
