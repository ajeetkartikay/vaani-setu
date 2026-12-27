"""On Render's free plan the server visits itself, so that it is not stopped between visitors."""
import os
import subprocess
import time

from fastapi.testclient import TestClient

from app import main

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def test_only_where_it_is_hosted(monkeypatch):
    monkeypatch.delenv("RENDER_EXTERNAL_URL", raising=False)
    assert main.awake_url() is None
    monkeypatch.setenv("RENDER_EXTERNAL_URL", "https://example.test/")
    assert main.awake_url() == "https://example.test/api/health"
    monkeypatch.setenv("KEEP_AWAKE", "off")
    assert main.awake_url() is None


def test_it_keeps_visiting_after_a_failed_visit(monkeypatch):
    seen = []

    async def get(self, url):
        seen.append(url)
        raise (main.httpx.ConnectError("down") if len(seen) % 2 else RuntimeError("anything else"))
    monkeypatch.setenv("RENDER_EXTERNAL_URL", "https://example.test")
    monkeypatch.setattr(main, "KEEP_AWAKE_EVERY", 0.01)
    monkeypatch.setattr(main.httpx.AsyncClient, "get", get)
    with TestClient(main.app):
        time.sleep(0.2)
    n = len(seen)
    assert n > 2 and set(seen) == {"https://example.test/api/health"}
    time.sleep(0.05)
    assert len(seen) == n


def test_an_uptime_monitor_can_ask_with_head():
    assert TestClient(main.app).head("/api/health").status_code == 200


def test_screens_are_marked_as_ours():
    assert TestClient(main.app).get("/").headers["x-vaani-setu"] == "1"


def test_the_page_waits_for_the_server_and_rebuilds_the_conversation():
    r = subprocess.run(["node", "--test", "tests/engine-server.test.mjs"], cwd=ROOT, capture_output=True, text=True, timeout=60)
    assert r.returncode == 0, r.stdout
