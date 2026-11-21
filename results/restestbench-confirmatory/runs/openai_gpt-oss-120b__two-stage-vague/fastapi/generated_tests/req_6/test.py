import uuid

import pytest
import requests

BASE_URL = "http://localhost:8000"


def _signup_user(email: str, password: str, full_name: str = "Test User"):
    """Create a new user via the public signup endpoint."""
    resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json={"email": email, "password": password, "full_name": full_name},
    )
    resp.raise_for_status()
    return resp.json()  # returns UserPublic


def _login(email: str, password: str) -> str:
    """Obtain an access token for the given credentials."""
    resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={"username": email, "password": password},
    )
    resp.raise_for_status()
    return resp.json()["access_token"]


def _create_item(token: str, title: str, description: str | None = None):
    """Create a new item owned by the authenticated user."""
    headers = {"Authorization": f"Bearer {token}"}
    payload = {"title": title}
    if description is not None:
        payload["description"] = description
    resp = requests.post(f"{BASE_URL}/api/v1/items/", json=payload, headers=headers)
    resp.raise_for_status()
    return resp.json()  # returns ItemPublic


def _update_item(token: str, item_id: str, title: str | None = None, description: str | None = None):
    """Update an existing item."""
    headers = {"Authorization": f"Bearer {token}"}
    payload = {}
    if title is not None:
        payload["title"] = title
    if description is not None:
        payload["description"] = description
    resp = requests.put(
        f"{BASE_URL}/api/v1/items/{item_id}",
        json=payload,
        headers=headers,
    )
    return resp


def test_update_item_as_owner():
    # ----- Arrange -----------------------------------------------------------
    # 1. Create a unique user
    unique_id = uuid.uuid4().hex
    email = f"test_user_{unique_id}@example.com"
    password = "StrongPass123!"
    _signup_user(email, password)

    # 2. Log in to obtain an access token
    token = _login(email, password)

    # 3. Create an item owned by this user
    original_title = "Original Title"
    original_description = "Original description."
    created_item = _create_item(token, original_title, original_description)

    item_id = created_item["id"]
    original_owner_id = created_item["owner_id"]

    # ----- Act ---------------------------------------------------------------
    new_title = "Updated Title"
    new_description = "Updated description."
    update_resp = _update_item(token, item_id, title=new_title, description=new_description)

    # ----- Assert ------------------------------------------------------------
    # Claim: An authenticated owner can successfully update an item's title and description via PUT
    assert update_resp.status_code == 200, f"Expected 200 OK, got {update_resp.status_code}"

    updated_item = update_resp.json()

    # Claim: The updated item response contains the same id as the original item.
    assert updated_item["id"] == item_id, "Item ID changed after update"

    # Claim: The updated item response contains the same owner_id as the original item.
    assert updated_item["owner_id"] == original_owner_id, "Owner ID changed after update"

    # Claim: The updated item response's title matches the new title provided in the update request.
    assert updated_item["title"] == new_title, "Title was not updated correctly"

    # Claim: The updated item response's description matches the new description provided in the update request.
    assert updated_item["description"] == new_description, "Description was not updated correctly"
