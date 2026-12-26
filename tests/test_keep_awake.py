"""On Render's free plan the server visits itself, so that it is not stopped between visitors."""
import time

from fastapi.testclient import TestClient

from app import main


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
        raise main.httpx.ConnectError("down")
    monkeypatch.setenv("RENDER_EXTERNAL_URL", "https://example.test")
    monkeypatch.setattr(main, "KEEP_AWAKE_EVERY", 0.01)
    monkeypatch.setattr(main.httpx.AsyncClient, "get", get)
    with TestClient(main.app):
        time.sleep(0.2)
    n = len(seen)
    assert n > 2 and set(seen) == {"https://example.test/api/health"}
    time.sleep(0.05)
    assert len(seen) == n
