```python
import uuid

import pytest
import requests

BASE_URL = "http://localhost:3000/api"


def _random_user():
    """Generate a unique user payload."""
    uid = uuid.uuid4().hex[:8]
    return {
        "username": f"user_{uid}",
        "email": f"user_{uid}@example.com",
        "password": "Password123!",
    }


def register_user(user):
    """Register a new user."""
    resp = requests.post(
        f"{BASE_URL}/users",
        json={"user": user},
    )
    assert resp.status_code == 201, "User registration must succeed"
    return resp.json()["user"]


def login_user(email, password):
    """Log in and obtain a JWT token."""
    resp = requests.post(
        f"{BASE_URL}/users/login",
        json={"user": {"email": email, "password": password}},
    )
    assert resp.status_code in (200, 201), "Login must succeed"
    return resp.json()["user"]["token"]


def get_current_user(token):
    """Retrieve the current user profile."""
    resp = requests.get(
        f"{BASE_URL}/user",
        headers={"Authorization": f"Token {token}"},
    )
    assert resp.status_code == 200, "GET /user must succeed"
    return resp.json()["user"]


def update_current_user(token, payload):
    """Update the current user."""
    resp = requests.put(
        f"{BASE_URL}/user",
        headers={"Authorization": f"Token {token}"},
        json={"user": payload},
    )
    return resp


@pytest.fixture
def auth_token():
    """Create a fresh user and return its authentication token."""
    user = _random_user()
    register_user(user)
    return login_user(user["email"], user["password"])


def test_put_user_success_and_get_reflects_changes(auth_token):
    """
    Claim:
    A PUT request to /user with a valid authentication token and a non‑empty user payload
    returns HTTP 200 and the response body contains the updated user fields.
    After a successful PUT /user, a subsequent GET /user (using the same token) returns
    the same updated field values that were sent in the update request.
    """
    token = auth_token

    # New values for the update
    new_data = {
        "email": f"new_{uuid.uuid4().hex[:6]}@example.com",
        "bio": "Updated bio",
        "image": "https://example.com/avatar.png",
    }

    # Perform the update
    put_resp = update_current_user(token, new_data)
    assert put_resp.status_code == 200, "PUT /user should return 200"

    put_json = put_resp.json()
    # Unwrapped response – fields are at the top level
    for field, value in new_data.items():
        assert put_json.get(field) == value, f"Field '{field}' should be updated in response"

    # Verify via GET
    get_user = get_current_user(token)
    for field, value in new_data.items():
        assert get_user.get(field) == value, f"Field '{field}' should be persisted after GET /user"


def test_put_user_without_token_returns_401():
    """
    Claim:
    A PUT request to /user without an authentication token returns HTTP 401 (Unauthorized).
    """
    # Attempt update without Authorization header
    resp = requests.put(
