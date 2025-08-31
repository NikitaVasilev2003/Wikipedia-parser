import asyncio
from unittest.mock import patch, MagicMock

from app.wiki import fetch_title, fetch_title_async

HTML = """
<html><head><title>FastAPI - Wikipedia</title></head><body></body></html>
""".strip()


def test_fetch_title_sync_ok():
    with patch("app.wiki.requests.get") as mget:
        resp = MagicMock()
        resp.text = HTML
        resp.raise_for_status = MagicMock()
        mget.return_value = resp
        title, duration = fetch_title("https://en.wikipedia.org/wiki/FastAPI")
        assert title == "FastAPI"
        assert duration >= 0


def test_fetch_title_async_ok(event_loop):
    class AResp:
        def __init__(self, text):
            self.text = text

        def raise_for_status(self):
            return None

    async def fake_get(url):
        return AResp(HTML)

    with patch("app.wiki.httpx.AsyncClient.get", side_effect=fake_get):
        title, duration = event_loop.run_until_complete(
            fetch_title_async("https://en.wikipedia.org/wiki/FastAPI")
        )
        assert title == "FastAPI"
        assert duration >= 0
