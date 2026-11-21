import pytest
import requests

BASE_URL = "http://localhost:3000/api"


def test_articles_pagination_limit_offset():
    """
    Exercise the GET /articles endpoint with limit and offset query parameters.
    No specific outcome assertions are made beyond basic structural checks,
    as no planned assertions are provided.
    """
    endpoint = "/articles"
    params = {"limit": 2, "offset": 1}

    response = requests.get(f"{BASE_URL}{endpoint}", params=params)

    # Basic structural preconditions
    assert response.status_code == 200, "Expected HTTP 200 response"
    data = response.json()
    assert isinstance(data, dict), "Response JSON should be an object"
    assert "articles" in data, "Response should contain 'articles' field"
    assert "articlesCount" in data, "Response should contain 'articlesCount' field"
