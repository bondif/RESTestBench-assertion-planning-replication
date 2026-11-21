import pytest
import requests

BASE_URL = "http://localhost:8000"


def test_create_item_with_description_exceeding_max_length():
    # 1. Register a new user
    signup_url = f"{BASE_URL}/api/v1/users/signup"
    signup_payload = {
        "email": "test55@example.com",
        "password": "validpass123",
        "full_name": None,
    }
    signup_resp = requests.post(signup_url, json=signup_payload)
    assert signup_resp.status_code == 200, f"Signup failed: {signup_resp.text}"
    signup_data = signup_resp.json()
    assert isinstance(signup_data, dict)
    assert "email" in signup_data and signup_data["email"] == "test55@example.com"
    assert "id" in signup_data and isinstance(signup_data["id"], str)

    # 2. Login to obtain an access token
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_payload = {
        "username": "test55@example.com",
        "password": "validpass123",
    }
    login_resp = requests.post(login_url, data=login_payload)
    assert login_resp.status_code == 200, f"Login failed: {login_resp.text}"
    login_data = login_resp.json()
    assert isinstance(login_data, dict)
    assert "access_token" in login_data
    token = login_data["access_token"]
    assert isinstance(token, str) and token

    # 3. Attempt to create an item with a description that is 256 characters long
    create_item_url = f"{BASE_URL}/api/v1/items/"
    headers = {"Authorization": f"Bearer {token}"}
    item_payload = {
        "title": "Valid Title",
        "description": "a" * 256,  # exceeds maxLength of 255
    }
    item_resp = requests.post(create_item_url, json=item_payload, headers=headers)

    # 4. Verify that the response is a validation error (422)
    assert item_resp.status_code == 422, f"Expected 422, got {item_resp.status_code}: {item_resp.text}"
    error_body = item_resp.json()
    assert isinstance(error_body, dict), "Error response is not a JSON object"
    assert "detail" in error_body, "Missing 'detail' in error response"
    detail = error_body["detail"]
    assert isinstance(detail, list) and len(detail) > 0, "'detail' should be a non‑empty list"

    # Each entry in 'detail' should contain 'loc', 'msg', and 'type'
    for entry in detail:
        assert isinstance(entry, dict), "Each detail entry must be a dict"
        for key in ("loc", "msg", "type"):
            assert key in entry, f"Detail entry missing key '{key}'"
        assert isinstance(entry["loc"], list), "'loc' must be a list"
        assert isinstance(entry["msg"], str), "'msg' must be a string"
        assert isinstance(entry["type"], str), "'type' must be a string"

    # Specifically, ensure that the validation error mentions the 'description' field
    description_errors = [
        e for e in detail if any(loc == "description" for loc in e["loc"])
    ]
    assert description_errors, "No validation error reported for 'description' field"
