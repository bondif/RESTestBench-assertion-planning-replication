import pytest
import requests

BASE_URL = "http://localhost:8000"


def test_invalid_item_uuid_returns_422():
    # 1. Register a new user
    signup_resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json={"email": "test60@example.com", "password": "validpass123"},
    )
    assert signup_resp.status_code == 200, f"Signup failed: {signup_resp.text}"
    signup_json = signup_resp.json()
    assert "email" in signup_json and signup_json["email"] == "test60@example.com"
    assert "id" in signup_json, "Signup response missing user id"

    # 2. Login to obtain an access token
    login_resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={"username": "test60@example.com", "password": "validpass123"},
    )
    assert login_resp.status_code == 200, f"Login failed: {login_resp.text}"
    login_json = login_resp.json()
    token = login_json.get("access_token")
    assert token, "Login response missing access_token"

    # 3. Attempt to GET an item with an invalid UUID
    headers = {"Authorization": f"Bearer {token}"}
    invalid_item_resp = requests.get(
        f"{BASE_URL}/api/v1/items/not-a-uuid", headers=headers
    )
    assert (
        invalid_item_resp.status_code == 422
    ), f"Expected 422, got {invalid_item_resp.status_code}: {invalid_item_resp.text}"

    # 4. Validate the structure of the validation error response
    error_json = invalid_item_resp.json()
    assert isinstance(error_json, dict), "Error response is not a JSON object"
    assert "detail" in error_json, "Error response missing 'detail' field"
    detail = error_json["detail"]
    assert isinstance(detail, list) and len(detail) > 0, "'detail' should be a non‑empty list"

    # Each item in detail should contain loc, msg, and type
    for err in detail:
        assert isinstance(err, dict), "Each error entry should be a dict"
        for key in ("loc", "msg", "type"):
            assert key in err, f"Error entry missing '{key}' key"

    # At least one error should point to the path parameter 'id'
    assert any(
        "id" in err.get("loc", []) for err in detail
    ), "No validation error references the 'id' path parameter"
