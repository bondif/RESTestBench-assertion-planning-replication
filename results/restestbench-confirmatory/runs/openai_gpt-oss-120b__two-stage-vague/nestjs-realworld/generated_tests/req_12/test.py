import requests

BASE_URL = "http://localhost:3000/api"


def test_get_articles_filtered_by_tag():
    """
    Exercise the GET /articles endpoint with a tag filter.
    No assertions are made because the planned_assertions list is empty.
    """
    tag = "test-tag"
    # Perform the request; auth is optional for this endpoint
    requests.get(f"{BASE_URL}/articles", params={"tag": tag})
