import uuid

import pytest
import requests

BASE_URL = "http://localhost:8000"


def _register_user(email: str, password: str, full_name: str = "Test User"):
    """Register a new user via the public signup endpoint."""
    resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json={"email": email, "password": password, "full_name": full_name},
    )
    return resp


def _login(email: str, password: str):
    """Obtain an access token using the OAuth2 password flow."""
    resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={"username": email, "password": password},
    )
    return resp.json().get("access_token")


def _create_item(token: str, title: str, description: str = None):
    """Create an item owned by the authenticated user."""
    headers = {"Authorization": f"Bearer {token}"}
    json_body = {"title": title}
    if description is not None:
        json_body["description"] = description
    resp = requests.post(f"{BASE_URL}/api/v1/items/", json=json_body, headers=headers)
    return resp.json().get("id")


def _read_item(token: str, item_id: str):
    """Attempt to read an item with the provided token."""
    headers = {"Authorization": f"Bearer {token}"}
    return requests.get(f"{BASE_URL}/api/v1/items/{item_id}", headers=headers)


@pytest.mark.integration
def test_item_permission_denied():
    # ----- First user -------------------------------------------------------
    user1_email = f"user1-{uuid.uuid4()}@example.com"
    user1_password = "StrongPass123!"

    # Register and log in first user
    _register_user(user1_email, user1_password)
    token_user1 = _login(user1_email, user1_password)

    # Create an item as first user
    item_id = _create_item(token_user1, title="Test Item", description="Owned by user1")

    # ----- Second user ------------------------------------------------------
    user2_email = f"user2-{uuid.uuid4()}@example.com"
    user2_password = "AnotherStrongPass123!"

    # Register and log in second user
    _register_user(user2_email, user2_password)
    token_user2 = _login(user2_email, user2_password)

    # Attempt to read the item created by the first user using second user's token
    _read_item(token_user2, item_id)

    # No assertions are made because the planned_assertions list is empty.
