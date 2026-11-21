```python
import uuid

import pytest
import requests


BASE_URL = "http://localhost:8000"


def login(username: str, password: str) -> str:
    """Return a bearer access token for the given credentials."""
    resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={"username": username, "password": password},
    )
    assert resp.status_code == 200, f"Login failed: {resp.text}"
    data = resp.json()
    assert "access_token" in data, "Token not present in login response"
    return data["access_token"]


def create_user(token: str, email: str, password: str, full_name: str) -> dict:
    """Create a user via the admin‑protected endpoint and return the JSON body."""
    headers = {"Authorization": f"Bearer {token}"}
    payload = {
        "email": email,
        "password": password,
        "full_name": full_name,
    }
    resp = requests.post(f"{BASE_URL}/api/v1/users/", json=payload, headers=headers)
    assert resp.status_code == 200, f"User creation failed: {resp.text}"
    user = resp.json()
    # Verify required fields
    assert "id" in user and isinstance(user["id"], str)
    assert "email" in user and user["email"] == email
    return user


def get_user(token: str, user_id: str) -> dict:
    """Retrieve a user by id."""
    headers = {"Authorization": f"Bearer {token}"}
    resp = requests.get(f"{BASE_URL}/api/v1/users/{user_id}", headers=headers)
    assert resp.status_code == 200, f"Get user failed: {resp.text}"
    return resp.json()


def patch_user_email(token: str, user_id: str, new_email: str) -> requests.Response:
    """Attempt to update a user's email."""
    headers = {"Authorization": f"Bearer {token}"}
    payload = {"email": new_email}
    return requests.patch(
        f"{BASE_URL}/api/v1/users/{user_id}", json=payload, headers=headers
    )


def test_admin_cannot_change_user_email_to_existing_one():
    # ----------------------------------------------------------------------
    # Arrange – log in as admin and create two distinct users
    # ----------------------------------------------------------------------
    admin_token = login("admin@example.com", "password123")

    # generate unique emails for the test run
    email_user1 = f"user1_{uuid.uuid4().hex[:8]}@example.com"
    email_user2 = f"user2_{uuid.uuid4().hex[:8]}@example.com"
    password = "StrongPass123!"
    full_name = "Test User"

    user1 = create_user(admin_token, email_user1, password, full_name)
    user2 = create_user(admin_token, email_user2, password, full_name)

    # ----------------------------------------------------------------------
    # Act – admin tries to set user2's email to user1's email
    # ----------------------------------------------------------------------
    resp = patch_user_email(admin_token, user2["id"], email_user1)

    # ----------------------------------------------------------------------
    # Assert – the operation must be rejected with a validation error
    # ----------------------------------------------------------------------
    assert resp.status_code == 422, f"Expected 422, got {resp.status_code}: {resp.text}"
    body = resp.json()
    assert "detail" in body and isinstance(body["detail"], list), "Missing validation detail"
    # At least one error message should mention the email field
    email_errors = [
        err for err in body["detail"]
        if isinstance(err, dict) and "msg" in err and "email" in err["msg"].lower()
    ]
    assert email_errors, f"No email
