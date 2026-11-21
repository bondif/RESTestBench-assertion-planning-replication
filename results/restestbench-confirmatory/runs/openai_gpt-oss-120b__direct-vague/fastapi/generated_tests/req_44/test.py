import uuid

import pytest
import requests

BASE_URL = "http://localhost:8000"


def _signup(email: str, password: str, full_name: str) -> dict:
    """Create a new user via the public signup endpoint."""
    resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json={"email": email, "password": password, "full_name": full_name},
    )
    assert resp.status_code == 200, f"Signup failed: {resp.text}"
    data = resp.json()
    # Expected fields: email, id, is_active, is_superuser, full_name
    assert "id" in data and isinstance(data["id"], str)
    return data


def _login(email: str, password: str) -> str:
    """Obtain an access token for a user."""
    resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={"username": email, "password": password},
    )
    assert resp.status_code == 200, f"Login failed: {resp.text}"
    token_data = resp.json()
    assert "access_token" in token_data and isinstance(token_data["access_token"], str)
    return token_data["access_token"]


def _auth_headers(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}


def _delete_user(user_id: str, token: str) -> requests.Response:
    """Attempt to delete a user by id using the supplied token."""
    return requests.delete(
        f"{BASE_URL}/api/v1/users/{user_id}",
        headers=_auth_headers(token),
    )


def _delete_self(token: str) -> None:
    """Delete the authenticated user via the /me endpoint."""
    resp = requests.delete(f"{BASE_URL}/api/v1/users/me", headers=_auth_headers(token))
    assert resp.status_code == 200, f"Self‑delete failed: {resp.text}"


def test_user_cannot_delete_another_user():
    # ----- Arrange: create two distinct users -----
    email1 = f"user1_{uuid.uuid4().hex}@example.com"
    email2 = f"user2_{uuid.uuid4().hex}@example.com"
    password = "StrongPass123!"
    full_name = "Test User"

    user1 = _signup(email1, password, full_name)
    user2 = _signup(email2, password, full_name)

    token1 = _login(email1, password)
    token2 = _login(email2, password)

    # ----- Act: user1 tries to delete user2 -----
    resp = _delete_user(user2["id"], token1)

    # ----- Assert: operation must be forbidden (cannot delete another user) -----
    assert resp.status_code == 403, (
        f"Expected 403 Forbidden when deleting another user, got {resp.status_code}: {resp.text}"
    )
    # Optional: verify error structure if present
    try:
        body = resp.json()
        # FastAPI typically returns {"detail": "..."} for permission errors
        assert "detail" in body, "Expected 'detail' key in error response"
        assert isinstance(body["detail"], str)
    except ValueError:
        # Non‑JSON response is also acceptable as long as status is 403
        pass

    # ----- Cleanup: delete both users via their own credentials -----
    _delete_self(token1)
    _delete_self(token2)
