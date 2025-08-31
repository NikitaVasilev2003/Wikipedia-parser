from unittest.mock import patch
from fastapi.testclient import TestClient

from app.main import app


def test_parse_single_error_db(monkeypatch):
    client = TestClient(app)

    with patch("app.wiki.requests.get") as mget:

        class Err:
            def raise_for_status(self):
                raise ValueError("boom")

        mget.return_value = Err()
        r = client.get(
            "/parse", params={"url": "https://en.wikipedia.org/wiki/FastAPI"}
        )
        assert r.status_code == 400
        assert "Failed to fetch URL" in r.text


def test_parse_batch_partial_errors(client):
    class AResp:
        def __init__(self, text):
            self.text = text

        def raise_for_status(self):
            return None

    async def fake_get(url):
        if url.endswith("FastAPI"):
            raise RuntimeError("fail")
        return AResp(
            "<html><head><title>Python (programming language) - Wikipedia</title></head></html>"
        )

    with patch("app.wiki.httpx.AsyncClient.get", side_effect=fake_get):
        r = client.post(
            "/parse-batch",
            json={
                "urls": [
                    "https://en.wikipedia.org/wiki/FastAPI",
                    "https://en.wikipedia.org/wiki/Python_(programming_language)",
                ]
            },
        )
        assert r.status_code == 200
        data = r.json()
        assert len(data["results"]) == 1
        assert len(data["errors"]) == 1
