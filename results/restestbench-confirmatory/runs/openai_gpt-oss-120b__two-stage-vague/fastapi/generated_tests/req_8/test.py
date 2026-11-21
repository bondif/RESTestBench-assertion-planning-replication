```python
import uuid

import pytest
import requests

BASE_URL = "http://localhost:8000"


def _signup_user(email: str, password: str, full_name: str) -> dict:
    """Create a new user via the public signup endpoint."""
    resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json={"email": email, "password": password, "full_name": full_name},
    )
    resp.raise_for_status()
    return resp.json()  # returns a UserPublic object


def _login_user(email: str, password: str) -> str:
    """Obtain an access token for a user."""
    data = {
        "username": email,
        "password": password,
        # grant_type defaults to "password" per the spec; omit to use default
    }
    resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data=data,
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    resp.raise_for_status()
    return resp.json()["access_token"]


def _create_item(token: str, title: str, description: str | None = None) -> dict:
    """Create an item owned by the authenticated user."""
    headers = {"Authorization": f"Bearer {token}"}
    payload = {"title": title}
    if description is not None:
        payload["description"] = description
    resp = requests.post(f"{BASE_URL}/api/v1/items/", json=payload, headers=headers)
    resp.raise_for_status()
    return resp.json()  # returns an ItemPublic object


def _update_item(token: str, item_id: str, update_data: dict) -> requests.Response:
    """Attempt to update an item."""
    headers = {"Authorization": f"Bearer {token}"}
    return requests.put(
        f"{BASE_URL}/api/v1/items/{item_id}", json=update_data, headers=headers
    )


@pytest.mark.parametrize(
    "owner_password, attacker_password",
    [("owner_pass123!", "attacker_pass123!")],
)
def test_user_cannot_update_another_users_item(owner_password: str, attacker_password: str):
    """
    Verify that:
    1. An authenticated user can update their own item (200 response with updated data).
    2. An authenticated user cannot update an item owned by a different user
       (403 Forbidden or 404 Not Found).
    """

    # ----------------------------------------------------------------------
    # Setup: create two distinct users
    # ----------------------------------------------------------------------
    owner_email = f"owner-{uuid.uuid4()}@example.com"
    attacker_email = f"attacker-{uuid.uuid4()}@example.com"
    full_name = "Test User"

    owner_info = _signup_user(owner_email, owner_password, full_name)
    attacker_info = _signup_user(attacker_email, attacker_password, full_name)

    owner_token = _login_user(owner_email, owner_password)
    attacker_token = _login_user(attacker_email, attacker_password)

    # ----------------------------------------------------------------------
    # Owner creates an item
    # ----------------------------------------------------------------------
    original_title = "Owner's Original Item"
    item = _create_item(owner_token, title=original_title)

    # ----------------------------------------------------------------------
    # Claim 1: Owner can successfully update their own item
    # ----------------------------------------------------------------------
    new_title = "Owner's Updated Item"
    resp_owner_update = _update_item(owner_token, item["id"], {"title": new_title})
    assert resp_owner_update.status_code == 200, "Owner should receive 200 on
