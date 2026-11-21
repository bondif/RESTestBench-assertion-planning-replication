import pytest
import requests


def test_article_pagination_with_limit_and_offset():
    base_url = "http://localhost:3000/api"

    # First, get all articles to know the total count
    response_all = requests.get(f"{base_url}/articles")
    assert response_all.status_code == 200
    data_all = response_all.json()
    assert "articles" in data_all
    assert "articlesCount" in data_all
    total_count = data_all["articlesCount"]

    # Test with limit=1, offset=0
    response_limit1 = requests.get(f"{base_url}/articles", params={"limit": 1, "offset": 0})
    assert response_limit1.status_code == 200
    data_limit1 = response_limit1.json()
    assert "articles" in data_limit1
    assert "articlesCount" in data_limit1
    assert len(data_limit1["articles"]) == 1
    assert data_limit1["articlesCount"] == total_count

    # Test with limit=2, offset=0
    response_limit2 = requests.get(f"{base_url}/articles", params={"limit": 2, "offset": 0})
    assert response_limit2.status_code == 200
    data_limit2 = response_limit2.json()
    assert "articles" in data_limit2
    assert "articlesCount" in data_limit2
    expected_count = min(2, total_count)
    assert len(data_limit2["articles"]) == expected_count
    assert data_limit2["articlesCount"] == total_count

    # Test with offset=1, limit=1 (should return the second article if it exists)
    if total_count > 1:
        response_offset1 = requests.get(f"{base_url}/articles", params={"limit": 1, "offset": 1})
        assert response_offset1.status_code == 200
        data_offset1 = response_offset1.json()
        assert "articles" in data_offset1
        assert "articlesCount" in data_offset1
        assert len(data_offset1["articles"]) == 1
        assert data_offset1["articlesCount"] == total_count

        # Verify that the article at offset 1 is different from the article at offset 0
        if data_limit1["articles"] and data_offset1["articles"]:
            assert data_limit1["articles"][0]["slug"] != data_offset1["articles"][0]["slug"]
