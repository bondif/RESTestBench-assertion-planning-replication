```python
import uuid
import random
import string

import pytest
import requests


BASE_URL = "http://localhost:8000"


def _random_email() -> str:
    return f"testuser_{uuid.uuid4().hex[:8]}@example.com"


def _random_password() -> str:
    # Ensure password meets the 8+ character requirement
    chars = string.ascii_letters + string.digits + "!@#$%^&*"
    return "".join(random.choice(chars) for _ in range(12))


def _is_valid_uuid(val: str) -> bool:
    try:
        uuid.UUID(val)
        return True
    except Exception:
        return False


def test_admin_creates_two_users_and_retrieves_all():
    # 1. Login as superuser
    login_resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={"username": "admin@example.com", "password": "password123"},
    )
    assert login_resp.status_code == 200, f"Login failed: {login_resp.text}"
    login_json = login_resp.json()
    assert "access_token" in login_json, "Missing access_token in login response"
    token = login_json["access_token"]
    auth_headers = {"Authorization": f"Bearer {token}"}

    # 2. Create two random users
    created_users = []
    for i in range(2):
        email = _random_email()
        password = _random_password()
        payload = {
            "email": email,
            "password": password,
            "full_name": f"Test User {i+1}",
        }
        create_resp = requests.post(
            f"{BASE_URL}/api/v1/users/",
            json=payload,
            headers=auth_headers,
        )
        assert create_resp.status_code == 200, f"User creation failed: {create_resp.text}"
        user_json = create_resp.json()
        # Verify required fields and types
        assert user_json.get("email") == email, "Created user email mismatch"
        assert isinstance(user_json.get("id"), str) and _is_valid_uuid(
            user_json["id"]
        ), "Created user id is not a valid UUID"
        assert isinstance(user_json.get("is_active"), bool), "is_active should be bool"
        assert isinstance(user_json.get("is_superuser"), bool), "is_superuser should be bool"
        # full_name may be None or string; if present, check type
        if "full_name" in user_json and user_json["full_name"] is not None:
            assert isinstance(user_json["full_name"], str), "full_name should be string"
        created_users.append(user_json)

    # 3. Retrieve all users
    list_resp = requests.get(f"{BASE_URL}/api/v1/users/", headers=auth_headers)
    assert list_resp.status_code == 200, f"List users failed: {list_resp.text}"
    list_json = list_resp.json()
    # Verify response structure
    assert "data" in list_json and isinstance(list_json["data"], list), "Missing or invalid 'data' field"
    assert "count" in list_json and isinstance(list_json["count"], int), "Missing or invalid 'count' field"
    assert list_json["count"] == len(list_json["data"]), "'count' does not match length of 'data'"

    # Verify each user object in the list
    for user in list_json["data"]:
        assert isinstance(user.get("email"), str), "User email should be string"
        assert isinstance(user.get("id"), str) and _is_valid_uuid(user["id"]), "User id should be a valid UUID"
        assert isinstance(user.get("is_active"), bool), "User is_active should be bool"
        assert isinstance(user.get("is_superuser"), bool), "User is_superuser should be bool"
        # full_name may be omitted or null
        if "full_name" in user and user["full_name"] is not None:
