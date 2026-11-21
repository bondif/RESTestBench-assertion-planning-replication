import uuid

import pytest
import requests

BASE_URL = "http://localhost:8000"


def _signup(email: str, password: str, full_name: str) -> dict:
    """Create a user via the public signup endpoint."""
    resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json={"email": email, "password": password, "full_name": full_name},
    )
    assert resp.status_code == 200, "Signup should succeed"
    return resp.json()  # UserPublic


def _login(username: str, password: str) -> str:
    """Obtain an access token via the OAuth2 password flow."""
    resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={"username": username, "password": password},
    )
    assert resp.status_code == 200, "Login should succeed"
    token = resp.json()["access_token"]
    return token


def _create_item(token: str, title: str, description: str | None = None) -> dict:
    """Create an item owned by the authenticated user."""
    headers = {"Authorization": f"Bearer {token}"}
    payload = {"title": title}
    if description is not None:
        payload["description"] = description
    resp = requests.post(f"{BASE_URL}/api/v1/items/", json=payload, headers=headers)
    assert resp.status_code == 200, "Item creation should succeed"
    return resp.json()  # ItemPublic


def _delete_item(token: str, item_id: str) -> requests.Response:
    """Attempt to delete an item."""
    headers = {"Authorization": f"Bearer {token}"}
    return requests.delete(f"{BASE_URL}/api/v1/items/{item_id}", headers=headers)


def _get_item(token: str, item_id: str) -> requests.Response:
    """Retrieve an item by its ID."""
    headers = {"Authorization": f"Bearer {token}"}
    return requests.get(f"{BASE_URL}/api/v1/items/{item_id}", headers=headers)


def test_user_cannot_delete_another_users_item():
    # ----- Arrange -----------------------------------------------------------
    # Create two distinct users
    user_a_email = f"user_a_{uuid.uuid4()}@example.com"
    user_b_email = f"user_b_{uuid.uuid4()}@example.com"
    password = "StrongPass123!"

    user_a = _signup(user_a_email, password, "User A")
    user_b = _signup(user_b_email, password, "User B")

    # Obtain access tokens for both users
    token_a = _login(user_a_email, password)
    token_b = _login(user_b_email, password)

    # User A creates an item
    item = _create_item(token_a, title="Test Item", description="Owned by User A")

    # ----- Assert creation matches the first claim ---------------------------
    assert "id" in item, "Created item must contain an id"
    assert "owner_id" in item, "Created item must contain an owner_id"
    assert item["owner_id"] == user_a["id"], "owner_id must match User A's id"

    item_id = item["id"]

    # ----- Act ---------------------------------------------------------------
    # User B attempts to delete the item created by User A
    delete_resp = _delete_item(token_b, item_id)

    # ----- Assert deletion attempt matches the second claim -------------------
    # Expect unauthorized/forbidden response
    assert delete_resp.status_code in (401, 403), (
        "User B should not be able to delete User A's item; "
        f"got {delete_resp.status_code}"
    )

    # Verify the item is still accessible (still exists)
    get_resp = _get_item(token_a, item_id)
    assert get_resp.status_code == 200, "Item should remain accessible after failed delete"
    fetched_item = get_resp.json()
    assert fetched_item["id"] == item_id, "Fetched item id must match the original"
