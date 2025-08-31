from unittest.mock import patch, MagicMock
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_parse_single_error_db():
    """Test error handling when database operations fail"""
    with patch("app.crud.create_article") as mock_create:
        mock_create.side_effect = Exception("Database error")

        with patch("app.wiki.requests.get") as mget:
            resp = MagicMock()
            resp.text = "<html><head><title>Test - Wikipedia</title></head></html>"
            resp.raise_for_status = MagicMock()
            mget.return_value = resp

            r = client.get(
                "/parse", params={"url": "https://en.wikipedia.org/wiki/Test"}
            )
            assert r.status_code == 500


def test_parse_single_error_fetch():
    """Test error handling when URL fetching fails"""
    with patch("app.wiki.requests.get") as mget:
        mget.side_effect = Exception("Network error")

        r = client.get("/parse", params={"url": "https://en.wikipedia.org/wiki/Test"})
        assert r.status_code == 400
        data = r.json()
        assert "Failed to fetch URL" in data["detail"]


def test_parse_batch_partial_errors():
    """Test batch parsing with some URLs failing"""

    # Mock the fetch_title_async function to simulate errors
    def mock_fetch_title_async(url: str):
        if "error" in url:
            raise Exception("Simulated error")
        return "Test Title", 0.1

    with patch("app.wiki.fetch_title_async", side_effect=mock_fetch_title_async):
        r = client.post(
            "/parse-batch",
            json={
                "urls": [
                    "https://en.wikipedia.org/wiki/Test",
                    "https://en.wikipedia.org/wiki/error",
                ]
            },
        )
        assert r.status_code == 200
        data = r.json()
        assert len(data["results"]) == 1
        assert len(data["errors"]) == 1
        assert "error" in data["errors"][0]
