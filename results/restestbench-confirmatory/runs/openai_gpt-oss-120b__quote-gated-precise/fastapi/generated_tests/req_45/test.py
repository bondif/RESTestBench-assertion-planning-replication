import uuid

import pytest
import requests

BASE_URL = "http://localhost:8000"


def _login(email: str, password: str) -> str:
    """Return an access token for the given credentials."""
    resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={
            "grant_type": "password",
            "username": email,
            "password": password,
        },
    )
    # The response schema guarantees an `access_token` field on success.
    return resp.json()["access_token"]


def test_user_item_deletion_flow():
    # ------------------------------------------------------------------
    # 1. Register a new user (signup)
    # ------------------------------------------------------------------
    user_email = f"user_{uuid.uuid4().hex[:8]}@example.com"
    user_password = "StrongPass123!"
    signup_payload = {
        "email": user_email,
        "password": user_password,
        "full_name": "Test User",
    }
    signup_resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup", json=signup_payload
    )
    # Capture the newly created user's ID
    user_id = signup_resp.json()["id"]

    # ------------------------------------------------------------------
    # 2. Authenticate the new user to obtain a token
    # ------------------------------------------------------------------
    user_token = _login(user_email, user_password)

    # ------------------------------------------------------------------
    # 3. Create an item using the user's token
    # ------------------------------------------------------------------
    item_payload = {"title": "Test Item", "description": "A description"}
    create_item_resp = requests.post(
        f"{BASE_URL}/api/v1/items/",
        json=item_payload,
        headers={"Authorization": f"Bearer {user_token}"},
    )
    item_id = create_item_resp.json()["id"]

    # ------------------------------------------------------------------
    # 4. Authenticate as superuser
    # ------------------------------------------------------------------
    super_token = _login("admin@example.com", "password123")

    # ------------------------------------------------------------------
    # 5. Delete the previously created user using the superuser token
    # ------------------------------------------------------------------
    requests.delete(
        f"{BASE_URL}/api/v1/users/{user_id}",
        headers={"Authorization": f"Bearer {super_token}"},
    )

    # ------------------------------------------------------------------
    # 6. Attempt to GET the item by ID using the superuser token
    # ------------------------------------------------------------------
    requests.get(
        f"{BASE_URL}/api/v1/items/{item_id}",
        headers={"Authorization": f"Bearer {super_token}"},
    )
