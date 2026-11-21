```python
import requests
import pytest


def test_create_item_title_too_long_validation_error():
    base_url = "http://localhost:8000"

    # 1. Register a new user
    signup_payload = {
        "email": "test54@example.com",
        "password": "validpass123",
    }
    signup_resp = requests.post(f"{base_url}/api/v1/users/signup", json=signup_payload)
    assert signup_resp.status_code == 200, f"Signup failed: {signup_resp.status_code} {signup_resp.text}"
    signup_data = signup_resp.json()
    assert isinstance(signup_data, dict)
    assert signup_data.get("email") == "test54@example.com"
    assert "id" in signup_data

    # 2. Login to obtain an access token
    login_payload = {
        "username": "test54@example.com",
        "password": "validpass123",
    }
    login_resp = requests.post(f"{base_url}/api/v1/login/access-token", data=login_payload)
    assert login_resp.status_code == 200, f"Login failed: {login_resp.status_code} {login_resp.text}"
    login_data = login_resp.json()
    assert isinstance(login_data, dict)
    assert "access_token" in login_data
    token = login_data["access_token"]
    auth_headers = {"Authorization": f"Bearer {token}"}

    # 3. Attempt to create an item with a title that exceeds the max length (256 chars)
    long_title = "a" * 256
    item_payload = {
        "title": long_title,
        "description": "Test description",
    }
    item_resp = requests.post(
        f"{base_url}/api/v1/items/",
        json=item_payload,
        headers=auth_headers,
    )
    assert item_resp.status_code == 422, f"Expected 422, got {item_resp.status_code} {item_resp.text}"
    error_body = item_resp.json()
    assert isinstance(error_body, dict)
    assert "detail" in error_body
    assert isinstance(error_body["detail"], list)

    # Verify that the validation error concerns the 'title' field and mentions max length
    title_errors = [
        err for err in error_body["detail"] if "title" in err.get("loc", [])
    ]
    assert title_errors, "No validation error reported for the 'title' field"

    assert any(
        ("max length" in err.get("msg", "").lower() or "at most 255" in err.get("msg", "").lower())
        for err in title_errors
    ), "Error message does not indicate a max‑length violation for '
