import pytest
import requests

BASE_URL = "http://localhost:8000"
LOGIN_URL = f"{BASE_URL}/api/v1/login/access-token"
ME_URL = f"{BASE_URL}/api/v1/users/me"

SUPERUSER_EMAIL = "admin@example.com"
SUPERUSER_PASSWORD = "password123"


def test_superuser_retrieves_own_profile():
    # 1. Obtain access token for the superuser
    login_response = requests.post(
        LOGIN_URL,
        data={
            "username": SUPERUSER_EMAIL,
            "password": SUPERUSER_PASSWORD,
            "grant_type": "password",
        },
        headers={"Content-Type": "application/x-www-form-urlencoded"},
        timeout=10,
    )
    assert login_response.status_code == 200, f"Login failed: {login_response.text}"
    login_json = login_response.json()
    assert isinstance(login_json, dict), "Login response is not a JSON object"
    assert "access_token" in login_json, "access_token missing in login response"
    token = login_json["access_token"]
    assert isinstance(token, str) and token, "access_token is not a non‑empty string"

    # 2. Call the /users/me endpoint with the obtained token
    headers = {"Authorization": f"Bearer {token}"}
    me_response = requests.get(ME_URL, headers=headers, timeout=10)
    assert me_response.status_code == 200, f"/users/me failed: {me_response.text}"
    me_json = me_response.json()
    assert isinstance(me_json, dict), "/users/me response is not a JSON object"

    # 3. Validate the structure of the returned UserPublic object
    required_fields = {"email", "id"}
    optional_fields = {"is_active", "is_superuser", "full_name"}
    missing = required_fields - me_json.keys()
    assert not missing, f"Missing required fields in profile: {missing}"

    # 4. Validate field types
    assert isinstance(me_json["email"], str), "email is not a string"
    assert isinstance(me_json["id"], str), "id is not a string"
    if "is_active" in me_json:
        assert isinstance(me_json["is_active"], bool), "is_active is not a boolean"
    if "is_superuser" in me_json:
        assert isinstance(me_json["is_superuser"], bool), "is_superuser is not a boolean"
    if "full_name" in me_json and me_json["full_name"] is not None:
        assert isinstance(me_json["full_name"], str), "full_name is not a string when present"

    # 5. Verify the superuser's specific attributes
    assert me_json["email"] == SUPERUSER_EMAIL, "Returned email does not match superuser email"
    # Default values for a superuser in this project are True for both flags
    assert me_json.get("is_active", True) is True, "Superuser should be active"
    assert me_json.get("is_superuser", False) is True, "Superuser flag should be True"
