import uuid

import pytest
import requests

BASE_URL = "http://localhost:8000"


def register_user(email: str, password: str, full_name: str = "Test User"):
    """Register a new user via the public signup endpoint."""
    resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json={"email": email, "password": password, "full_name": full_name},
    )
    resp.raise_for_status()
    return resp.json()  # returns a UserPublic object


def obtain_token(email: str, password: str) -> str:
    """Obtain an OAuth2 access token for a user."""
    resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={"username": email, "password": password},
    )
    resp.raise_for_status()
    token_data = resp.json()
    # structural precondition: the token response must contain an access token
    assert "access_token" in token_data
    return token_data["access_token"]


def create_item(token: str, title: str = "Sample Item", description: str = None):
    """Create an item owned by the authenticated user."""
    headers = {"Authorization": f"Bearer {token}"}
    payload = {"title": title}
    if description is not None:
        payload["description"] = description
    resp = requests.post(f"{BASE_URL}/api/v1/items/", json=payload, headers=headers)
    resp.raise_for_status()
    return resp.json()  # returns an ItemPublic object


def delete_item(token: str, item_id: str):
    """Attempt to delete an item."""
    headers = {"Authorization": f"Bearer {token}"}
    return requests.delete(f"{BASE_URL}/api/v1/items/{item_id}", headers=headers)


@pytest.mark.integration
def test_user_cannot_delete_other_users_item():
    # --- First user ---------------------------------------------------------
    user1_email = f"user1-{uuid.uuid4()}@example.com"
    user1_password = "StrongPass123!"
    register_user(user1_email, user1_password)
    token_user1 = obtain_token(user1_email, user1_password)

    # Create an item as the first user
    item = create_item(token_user1, title="User1's Item")
    item_id = item["id"]

    # --- Second user --------------------------------------------------------
    user2_email = f"user2-{uuid.uuid4()}@example.com"
    user2_password = "AnotherStrongPass123!"
    register_user(user2_email, user2_password)
    token_user2 = obtain_token(user2_email, user2_password)

    # Attempt to delete the first user's item with the second user's token
    delete_resp = delete_item(token_user2, item_id)

    # Planned assertions ----------------------------------------------------
    # The response status code is 400.
    assert delete_resp.status_code == 400

    # The response body contains a 'detail' field with the value 'Not enough permissions'.
    body = delete_resp.json()
    assert body.get("detail") == "Not enough permissions"
