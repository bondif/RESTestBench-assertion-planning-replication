import pytest
import requests

BASE_URL = "http://localhost:8000"


def test_create_item_with_null_title_returns_422():
    # 1. Register a new user
    signup_url = f"{BASE_URL}/api/v1/users/signup"
    signup_payload = {
        "email": "test63@example.com",
        "password": "validpass123"
    }
    signup_resp = requests.post(signup_url, json=signup_payload)
    assert signup_resp.status_code == 200, f"Signup failed: {signup_resp.text}"
    signup_data = signup_resp.json()
    assert isinstance(signup_data, dict)
    assert "email" in signup_data and signup_data["email"] == signup_payload["email"]
    assert "id" in signup_data

    # 2. Login to obtain an access token
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_payload = {
        "username": signup_payload["email"],
        "password": signup_payload["password"]
    }
    login_resp = requests.post(login_url, data=login_payload)
    assert login_resp.status_code == 200, f"Login failed: {login_resp.text}"
    token_data = login_resp.json()
    assert isinstance(token_data, dict)
    assert "access_token" in token_data
    access_token = token_data["access_token"]
    assert isinstance(access_token, str) and access_token

    # 3. Attempt to create an item with a null title
    create_item_url = f"{BASE_URL}/api/v1/items/"
    headers = {"Authorization": f"Bearer {access_token}"}
    item_payload = {
        "title": None,
        "description": "Test description"
    }
    create_resp = requests.post(create_item_url, json=item_payload, headers=headers)

    # 4. Verify that the response is a validation error (422)
    assert create_resp.status_code == 422, f"Expected 422, got {create_resp.status_code}: {create_resp.text}"
    error_body = create_resp.json()
    assert isinstance(error_body, dict)
    assert "detail" in error_body
    assert isinstance(error_body["detail"], list)
    # At least one validation error should refer to the 'title' field
    title_error_present = any(
        isinstance(err, dict) and "title" in err.get("loc", [])
        for err in error_body["detail"]
    )
    assert title_error_present, "Validation error for 'title' field not found in response"
