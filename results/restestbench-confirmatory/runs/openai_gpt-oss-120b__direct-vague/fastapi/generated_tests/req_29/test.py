import uuid
import requests
import pytest

BASE_URL = "http://localhost:8000"


def _random_email() -> str:
    return f"test_{uuid.uuid4().hex}@example.com"


def _create_user(email: str, password: str, full_name: str) -> dict:
    resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json={"email": email, "password": password, "full_name": full_name},
    )
    assert resp.status_code == 200, f"Signup failed: {resp.text}"
    data = resp.json()
    assert "id" in data and isinstance(data["id"], str)
    assert data.get("email") == email
    return data


def _login(email: str, password: str) -> str:
    resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={"username": email, "password": password},
    )
    assert resp.status_code == 200, f"Login failed: {resp.text}"
    token_data = resp.json()
    assert "access_token" in token_data and isinstance(token_data["access_token"], str)
    return token_data["access_token"]


def _update_me(token: str, new_email: str, new_full_name: str) -> dict:
    headers = {"Authorization": f"Bearer {token}"}
    resp = requests.patch(
        f"{BASE_URL}/api/v1/users/me",
        json={"email": new_email, "full_name": new_full_name},
        headers=headers,
    )
    assert resp.status_code == 200, f"Update failed: {resp.text}"
    data = resp.json()
    # Verify required fields
    assert "id" in data and isinstance(data["id"], str)
    assert data.get("email") == new_email
    assert data.get("full_name") == new_full_name
    return data


def test_user_can_update_self_with_new_name_and_email():
    # Arrange: create a user
    original_email = _random_email()
    password = "StrongPass123!"
    original_full_name = "Test User"
    user = _create_user(original_email, password, original_full_name)

    # Act: obtain auth token
    token = _login(original_email, password)

    # Act: update own profile
    updated_email = _random_email()
    updated_full_name = "Updated Name"
    updated_user = _update_me(token, updated_email, updated_full_name)

    # Assert: ensure the user id stays the same and fields are updated
    assert updated_user["id"] == user["id"]
    assert updated_user["email"] == updated_email
    assert updated_user["full_name"] == updated_full_name
