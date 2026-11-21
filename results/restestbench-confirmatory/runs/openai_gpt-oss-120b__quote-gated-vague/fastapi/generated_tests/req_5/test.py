import uuid

import pytest
import requests

BASE_URL = "http://localhost:8000"


def test_create_two_items_and_fetch_them():
    # ---------- 1. Register a new user (no auth required) ----------
    email = f"test_user_{uuid.uuid4().hex}@example.com"
    password = "StrongPass123!"
    signup_payload = {
        "email": email,
        "password": password,
        "full_name": "Test User",
    }
    signup_resp = requests.post(f"{BASE_URL}/api/v1/users/signup", json=signup_payload)
    assert signup_resp.status_code == 200, "User registration should succeed"

    # ---------- 2. Obtain an access token ----------
    token_resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={"username": email, "password": password},
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    assert token_resp.status_code == 200, "Login should succeed"
    token_data = token_resp.json()
    assert "access_token" in token_data, "Token response must contain access_token"
    auth_headers = {"Authorization": f"Bearer {token_data['access_token']}"}

    # ---------- 3. Create first item ----------
    item1_payload = {"title": "Item One"}
    create1_resp = requests.post(
        f"{BASE_URL}/api/v1/items/", json=item1_payload, headers=auth_headers
    )
    assert create1_resp.status_code == 200, "First item creation should succeed"
    item1 = create1_resp.json()
    assert "id" in item1, "Created item must have an id"
    item1_id = item1["id"]

    # ---------- 4. Create second item ----------
    item2_payload = {"title": "Item Two"}
    create2_resp = requests.post(
        f"{BASE_URL}/api/v1/items/", json=item2_payload, headers=auth_headers
    )
    assert create2_resp.status_code == 200, "Second item creation should succeed"
    item2 = create2_resp.json()
    assert "id" in item2, "Created item must have an id"
    item2_id = item2["id"]

    # ---------- 5. Fetch all items ----------
    fetch_resp = requests.get(f"{BASE_URL}/api/v1/items/", headers=auth_headers)
    assert fetch_resp.status_code == 200, "Fetching items should succeed"
    items_data = fetch_resp.json()
    assert "data" in items_data and isinstance(items_data["data"], list), "Response must contain a data list"

    # ---------- 6. Verify both created items are present ----------
    fetched_ids = {item["id"] for item in items_data["data"] if "id" in item}
    assert item1_id in fetched_ids, "First created item should appear in fetched list"
    assert item2_id in fetched_ids, "Second created item should appear in fetched list"
