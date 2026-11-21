import uuid

import pytest
import requests

BASE_URL = "http://localhost:8000"


def _post(url: str, json=None, data=None, headers=None):
    return requests.post(url, json=json, data=data, headers=headers)


def _get(url: str, headers=None):
    return requests.get(url, headers=headers)


def _delete(url: str, headers=None):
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
def test_user_item_deletion_flow(user_email: str, user_password: str, full_name: str):
    # 1. Register a new user
    signup_resp = _post(
        f"{BASE_URL}/api/v1/users/signup",
        json={
            "email": user_email,
            "password": user_password,
            "full_name": full_name,
        },
    )
    signup_data = signup_resp.json()
    user_id = signup_data.get("id")

    # 2. Authenticate the new user to obtain an access token
    token_resp = _post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={
            "username": user_email,
            "password": user_password,
        },
    )
    token_data = token_resp.json()
    user_token = token_data.get("access_token")
    auth_headers = {"Authorization": f"Bearer {user_token}"}

    # 3. Create an item using the user's token
    item_resp = _post(
        f"{BASE_URL}/api/v1/items/",
        json={"title": "Test Item", "description": "Created during test"},
        headers=auth_headers,
    )
    item_data = item_resp.json()
    item_id = item_data.get("id")

    # 4. Authenticate as superuser
    super_token_resp = _post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={"username": "admin@example.com", "password": "password123"},
    )
    super_token = super_token_resp.json().get("access_token")
    super_auth_headers = {"Authorization": f"Bearer {super_token}"}

    # 5. Delete the newly created user using superuser token
    _delete(f"{BASE_URL}/api/v1/users/{user_id}", headers=super_auth_headers)

    # 6. Attempt to retrieve the previously created item with superuser token
    _get(f"{BASE_URL}/api/v1/items/{item_id}", headers=super_auth_headers)
