import uuid

import pytest
import requests


BASE_URL = "http://localhost:8000"


def _login_as_superuser():
    """Obtain an access token for the default superuser."""
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    payload = {
        "username": "admin@example.com",
        "password": "password123",
    }
    resp = requests.post(login_url, data=payload)
    assert resp.status_code == 200, f"Login failed: {resp.text}"
    data = resp.json()
    assert isinstance(data, dict), "Login response is not a JSON object"
    assert "access_token" in data, "Missing access_token in login response"
    return data["access_token"]


def _create_user(token: str, email: str, password: str):
    """Create a user via the public endpoint."""
    url = f"{BASE_URL}/api/v1/users/"
    headers = {"Authorization": f"Bearer {token}"}
    payload = {"email": email, "password": password}
    resp = requests.post(url, json=payload, headers=headers)
    assert resp.status_code == 200, f"User creation failed: {resp.text}"
    data = resp.json()
    assert isinstance(data, dict), "Create user response is not a JSON object"
    for field in ("email", "id"):
        assert field in data, f"Missing '{field}' in created user response"
    assert data["email"] == email, "Created user email does not match request"
    return data["id"], data["email"]


def _list_users(token: str):
    """Retrieve the list of users."""
    url = f"{BASE_URL}/api/v1/users/"
    headers = {"Authorization": f"Bearer {token}"}
    resp = requests.get(url, headers=headers)
    assert resp.status_code == 200, f"List users failed: {resp.text}"
    data = resp.json()
    assert isinstance(data, dict), "List users response is not a JSON object"
    assert "data" in data and "count" in data, "Response missing 'data' or 'count'"
    assert isinstance(data["data"], list), "'data' is not a list"
    assert isinstance(data["count"], int), "'count' is not an integer"
    return data["data"], data["count"]


def test_superuser_create_two_users_and_verify_listing():
    # Step 1: Authenticate as superuser
    token = _login_as_superuser()

    # Step 2: Create two distinct users
    user_infos = []
    for _ in range(2):
        unique_email = f"test_user_{uuid.uuid4().hex[:8]}@example.com"
        user_id, email = _create_user(token, unique_email, "StrongPass!1")
        user_infos.append({"id": user_id, "email": email})

    # Step 3: Retrieve all users
    users_list, total_count = _list_users(token)

    # Verify that the total count is at least the number of users we created
    assert total_count >= len(user_infos), (
        f"Expected at least {len(user_infos)} users, got {total_count}"
    )

    # Step 4: Verify each created user appears in the list with correct email and id
    for created in user_infos:
        matching = next(
            (u for u in users_list if u.get("email") == created["email"]), None
        )
        assert matching is not None, f"Created user {created['email']} not found in list"
        assert matching.get("id") == created["id"], (
            f"User ID mismatch for {created['email']}: "
            f"expected {created['id']}, got {matching.get('id')}"
        )
        # Additional sanity checks on the user object structure
        assert isinstance(matching.get("email"), str), "Email field is not a string"
        assert isinstance(matching.get("id"), str), "ID field is not a string"
