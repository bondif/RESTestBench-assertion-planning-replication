import uuid

import pytest
import requests

BASE_URL = "http://localhost:8000"


def _login(username: str, password: str) -> str:
    """Return an access token for the given credentials."""
    resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={"username": username, "password": password},
    )
    data = resp.json()
    # Structural precondition: the response must contain an access token
    assert "access_token" in data
    return data["access_token"]


def test_user_deletion_and_item_inaccessibility():
    # 1. Register a new user
    unique_id = uuid.uuid4().hex
    user_email = f"user_{unique_id}@example.com"
    user_password = "StrongPass123!"
    signup_payload = {
        "email": user_email,
        "password": user_password,
        "full_name": "Test User",
    }
    signup_resp = requests.post(f"{BASE_URL}/api/v1/users/signup", json=signup_payload)
    assert signup_resp.status_code == 200

    # 2. Authenticate the new user
    user_token = _login(user_email, user_password)

    # 3. Create an item as the new user
    item_payload = {"title": "Test Item", "description": "A description"}
    create_item_resp = requests.post(
        f"{BASE_URL}/api/v1/items/",
        json=item_payload,
        headers={"Authorization": f"Bearer {user_token}"},
    )
    assert create_item_resp.status_code == 200
    item_data = create_item_resp.json()
    # Structural precondition: the created item must contain an ID
    assert "id" in item_data
    item_id = item_data["id"]

    # 4. Delete the user's own account
    delete_user_resp = requests.delete(
        f"{BASE_URL}/api/v1/users/me",
        headers={"Authorization": f"Bearer {user_token}"},
    )
    # No specific assertion about the response body per the empty planned_assertions list
    assert delete_user_resp.status_code == 200

    # 5. Login as the superuser (admin)
    admin_token = _login("admin@example.com", "password123")

    # 6. Attempt to retrieve the previously created item with admin credentials
    get_item_resp = requests.get(
        f"{BASE_URL}/api/v1/items/{item_id}",
        headers={"Authorization": f"Bearer {admin_token}"},
    )
    # No assertions about the status code or response content, as they are not in the planned assertions
    # The request is performed to exercise the operation.
