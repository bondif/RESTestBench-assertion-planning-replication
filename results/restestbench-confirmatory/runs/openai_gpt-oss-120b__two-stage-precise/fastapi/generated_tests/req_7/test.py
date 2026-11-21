import pytest
import requests

BASE_URL = "http://localhost:8000"


def test_update_nonexistent_item_returns_404():
    # Step 1: Authenticate as superuser to obtain an access token
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_payload = {
        "username": "admin@example.com",
        "password": "password123",
        # "grant_type" defaults to "password" per spec; omit to use default
    }
    login_response = requests.post(login_url, data=login_payload)
    assert login_response.status_code == 200, "Login failed"
    token = login_response.json().get("access_token")
    assert token, "No access token returned"

    # Step 2: Attempt to update a non‑existent item
    # Use a UUID that is extremely unlikely to exist
    nonexistent_item_id = "00000000-0000-0000-0000-000000000000"
    update_url = f"{BASE_URL}/api/v1/items/{nonexistent_item_id}"
    update_payload = {"title": "New Title"}  # valid ItemUpdate payload
    headers = {"Authorization": f"Bearer {token}"}

    update_response = requests.put(update_url, json=update_payload, headers=headers)

    # Assertions as specified in the requirement
    assert update_response.status_code == 404, "Expected 404 for non‑existent item"
    response_json = update_response.json()
    assert response_json.get("detail") == "Item not found", "Expected detail message 'Item not found'"
