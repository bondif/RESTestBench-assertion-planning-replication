import pytest
import requests
from datetime import datetime

BASE_URL = "http://localhost:3000/api"


def _parse_iso(dt_str: str) -> datetime:
    """Parse an ISO‑8601 datetime string, handling a trailing 'Z'."""
    if dt_str.endswith("Z"):
        dt_str = dt_str[:-1] + "+00:00"
    return datetime.fromisoformat(dt_str)


def test_articles_descending_by_created():
    """Verify that articles are returned in descending order by created date."""
    resp = requests.get(f"{BASE_URL}/articles", timeout=5)
    assert resp.status_code == 200, f"Unexpected status code: {resp.status_code}"

    payload = resp.json()
    assert isinstance(payload, dict), "Response payload is not a JSON object"
    assert "articles" in payload, "Response JSON does not contain 'articles' key"
    articles = payload["articles"]
    assert isinstance(articles, list), "'articles' is not a list"

    # Ensure each article has a 'created' field
    for article in articles:
        assert isinstance(article, dict), "Article entry is not an object"
        assert "created" in article, "Article missing 'created' field"

    # If there are at least two articles, check descending order
    if len(articles) > 1:
        created_dates = [_parse_iso(a["created"]) for a in articles]
        for earlier, later in zip(created_dates, created_dates[1:]):
            assert earlier >= later, (
                "Articles are not returned in descending order by created date: "
                f"{earlier.isoformat()} < {later.isoformat()}"
            )
