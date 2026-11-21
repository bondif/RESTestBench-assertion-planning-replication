```python
import uuid

import pytest
import requests

BASE_URL = "http://localhost:8000"


def test_user_deletion_cascades_item_removal():
    # 1. Register a new user
    email = f"testuser_{uuid.uuid4().hex}@example.com"
    password = "TestPass123!"
    signup_payload = {
        "email": email,
        "password": password,
        "full_name": "Test User",
    }
    r_signup = requests.post(f"{BASE_URL}/api/v1/users/signup", json=signup_payload)
    assert r_signup.status_code == 200, f"Signup failed: {r_signup.text}"
    signup_data = r_signup.json()
    assert isinstance(signup_data, dict)
    assert "id" in signup_data

    # 2. Authenticate the new user to obtain an access token
    r_token = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={"username": email, "password": password},
    )
    assert r_token.status_code == 200, f"Login failed: {r_token.text}"
    token_data = r_token.json()
    assert isinstance(token_data, dict)
    assert "access_token" in token_data
    user_token = token_data["access_token"]
    auth_header = {"Authorization": f"Bearer {user_token}"}

    # 3. Create an item using the user's token
    item_payload = {"title": "Test Item", "description": "A description"}
    r_create_item = requests.post(
        f"{BASE_URL}/api/v1/items/", json=item_payload, headers=auth_header
    )
    assert r_create_item.status_code == 200, f"Create item failed: {r_create_item.text}"
    item_data = r_create_item.json()
    assert isinstance(item_data, dict)
    assert "id" in item_data
    item_id = item_data["id"]

    # 4. Delete the user's own account
