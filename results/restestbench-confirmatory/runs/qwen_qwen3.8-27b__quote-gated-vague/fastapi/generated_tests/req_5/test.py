import pytest
import requests
import uuid


BASE_URL = "http://localhost:8000"


def _get_token() -> str:
    """Obtain an access token using the default superuser credentials."""
    resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={
            "username": "admin@example.com",
            "password": "admin12345",
            "grant_type": "password",
        },
    )
    assert resp.status_code == 200, f"Login failed: {resp.status_code} {resp.text}"
    return resp.json()["access_token"]


def test_create_two_items_and_fetch_all():
    token = _get_token()
    headers = {"Authorization": f"Bearer {token}"}

    # Create two items
    item1_title = f"Item One {uuid.uuid4().hex[:8]}"
    item2_title = f"Item Two {uuid.uuid4().hex[:8]}"

    resp1 = requests.post(
        f"{BASE_URL}/api/v1/items/",
        json={"title": item1_title, "description": "First test item"},
        headers=headers,
    )
    assert resp1.status_code == 200, f"Failed to create item 1: {resp1.status_code} {resp1.text}"
    item1 = resp1.json()
    assert item1["title"] == item1_title

    resp2 = requests.post(
        f"{BASE_URL}/api/v1/items/",
        json={"title": item2_title, "description": "Second test item"},
        headers=headers,
    )
    assert resp2.status_code == 200, f"Failed to create item 2: {resp2.status_code} {resp2.text}"
    item2 = resp2.json()
    assert item2["title"] == item2_title

    # Fetch all items
    resp_all = requests.get(
        f"{BASE_URL}/api/v1/items/",
        headers=headers,
    )
    assert resp_all.status_code == 200, f"Failed to fetch items: {resp_all.status_code} {resp_all.text}"
    items_data = resp_all.json()
    assert "data" in items_data
    assert "count" in items_data

    # Confirm the created items appear in the fetched list
    fetched_titles = [item["title"] for item in items_data["data"]]
    assert item1_title in fetched_titles, f"Item 1 '{item1_title}' not found in fetched items"
    assert item2_title in fetched_titles, f"Item 2 '{item2_title}' not found in fetched items"
