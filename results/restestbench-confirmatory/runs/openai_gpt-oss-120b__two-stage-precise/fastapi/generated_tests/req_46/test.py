import uuid

import pytest
import requests

BASE_URL = "http://localhost:8000"


def _post(url: str, json=None, data=None, headers=None):
    """Helper for POST requests."""
    return requests.post(url, json=json, data=data, headers=headers)


def _get(url: str, headers=None):
    """Helper for GET requests."""
    return requests.get(url, headers=headers)


def _delete(url: str, headers=None):
    """Helper for DELETE requests."""
    return requests.delete(url, headers=headers)


@pytest.mark.parametrize(
    "user_email,user_password,full_name",
    [
        (
            f"user_{uuid.uuid4().hex}@example.com",
            "StrongPass123!",
            "Test User",
        )
    ],
)
def test_user_lifecycle_and_item_access(user_email: str, user_password: str, full_name: str):
    # 1. Register a new user
    signup_resp = _post(
        f"{BASE_URL}/api/v1/users/signup",
        json={"email": user_email, "password": user_password, "full_name": full_name},
    )
    assert signup_resp.status_code == 200
    # 2. Authenticate the new user to obtain an access token
    token_resp = _post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={"username": user_email, "password": user_password},
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    assert token_resp.status_code == 200
    token_data = token_resp.json()
    assert "access_token" in token_data
    user_token = token_data["access_token"]
    auth_header = {"Authorization": f"Bearer {user_token}"}

    # 3. Create an item using the user's token
    item_resp = _post(
        f"{BASE_URL}/api/v1/items/",
        json={"title": "Test Item", "description": "A description"},
        headers=auth_header,
    )
    assert item_resp.status_code == 200
    item_data = item_resp.json()
    assert "id" in item_data
    item_id = item_data["id"]

    # 4. Delete the user's own account
    delete_user_resp = _delete(f"{BASE_URL}/api/v1/users/me", headers=auth_header)
    # No explicit assertion about response content per the empty planned_assertions list
    # (the request is exercised to ensure the endpoint works without raising an exception)

    # 5. Log in as the superuser (admin)
    admin_token_resp = _post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={"username": "admin@example.com", "password": "password123"},
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    assert admin_token_resp.status_code == 200
    admin_token = admin_token_resp.json()["access_token"]
    admin_auth_header = {"Authorization": f"Bearer {admin_token}"}

    # 6. Attempt to retrieve the previously created item as admin
    get_item_resp = _get(f"{BASE_URL}/api/v1/items/{item_id}", headers=admin_auth_header)
    # No assertions about status code or response body per the empty planned_assertions list
