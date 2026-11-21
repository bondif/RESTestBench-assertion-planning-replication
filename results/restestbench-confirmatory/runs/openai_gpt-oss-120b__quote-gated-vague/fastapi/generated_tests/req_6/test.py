import uuid

import requests

BASE_URL = "http://localhost:8000"


def test_update_item_as_owner():
    # ---------- 1. Register a new user ----------
    email = f"user_{uuid.uuid4().hex[:8]}@example.com"
    password = "StrongPass123!"
    signup_payload = {
        "email": email,
        "password": password,
        "full_name": "Test User",
    }
    resp_signup = requests.post(f"{BASE_URL}/api/v1/users/signup", json=signup_payload)
    # No assertions per the empty `planned_assertions` list

    # ---------- 2. Obtain an access token ----------
    token_payload = {
        "username": email,
        "password": password,
    }
    resp_token = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data=token_payload,
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    access_token = resp_token.json().get("access_token")
    auth_headers = {"Authorization": f"Bearer {access_token}"}

    # ---------- 3. Create an item ----------
    create_item_payload = {"title": "Original Title", "description": "Original description"}
    resp_create = requests.post(
        f"{BASE_URL}/api/v1/items/",
        json=create_item_payload,
        headers=auth_headers,
    )
    item = resp_create.json()
    item_id = item["id"]
    original_owner_id = item["owner_id"]

    # ---------- 4. Update the item's title and description ----------
    update_payload = {"title": "Updated Title", "description": "Updated description"}
    requests.put(
        f"{BASE_URL}/api/v1/items/{item_id}",
        json=update_payload,
        headers=auth_headers,
    )

    # ---------- 5. Retrieve the item to ensure it still exists ----------
    requests.get(
        f"{BASE_URL}/api/v1/items/{item_id}",
        headers=auth_headers,
    )
