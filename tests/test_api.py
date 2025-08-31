from unittest.mock import patch, MagicMock


def test_parse_single(client):
    html = "<html><head><title>FastAPI - Wikipedia</title></head></html>"
    with patch("app.wiki.requests.get") as mget:
        resp = MagicMock()
        resp.text = html
        resp.raise_for_status = MagicMock()
        mget.return_value = resp

        r = client.get(
            "/parse", params={"url": "https://en.wikipedia.org/wiki/FastAPI"}
        )
        assert r.status_code == 200
        data = r.json()
        assert data["title"] == "FastAPI"
        assert data["url"].endswith("/FastAPI")
        assert data["duration_seconds"] >= 0


def test_parse_batch(client):
    html = "<html><head><title>FastAPI - Wikipedia</title></head></html>"

    class AResp:
        def __init__(self, text):
            self.text = text

        def raise_for_status(self):
            return None

    async def fake_get(url):
        return AResp(html)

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
        assert len(data["results"]) == 2
        assert data["errors"] == []


def test_articles_list(client):
    # Seed one item via sync path mock
    html = "<html><head><title>FastAPI - Wikipedia</title></head></html>"
    with patch("app.wiki.requests.get") as mget:
        resp = MagicMock()
        resp.text = html
        resp.raise_for_status = MagicMock()
        mget.return_value = resp
        client.get("/parse", params={"url": "https://en.wikipedia.org/wiki/FastAPI"})

    r = client.get("/articles")
    assert r.status_code == 200
    arr = r.json()
    assert isinstance(arr, list)
    assert len(arr) >= 1
