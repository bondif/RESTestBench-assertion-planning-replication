import uuid
import requests
import pytest

BASE_URL = "http://localhost:8000"


def test_second_user_cannot_read_first_users_item():
    # Generate unique emails to avoid conflicts
    unique_id = str(uuid.uuid4())
    user1_email = f"user1_{unique_id}@example.com"
    user2_email = f"user2_{unique_id}@example.com"
    password = "password123"

    # 1. Register first user
    resp1 = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json={
            "email": user1_email,
            "password": password,
            "full_name": "User One"
        }
    )
    assert resp1.status_code == 200, f"Failed to register user 1: {resp1.text}"

    # 2. Get access token for first user
    resp_token1 = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={
            "username": user1_email,
            "password": password
        }
    )
    assert resp_token1.status_code == 200, f"Failed to get token for user 1: {resp_token1.text}"
    token1 = resp_token1.json()["access_token"]

    # 3. Create an item with the first user
    item_payload = {
        "title": "Test Item",
        "description": "An item created by user 1"
    }
    resp_item = requests.post(
        f"{BASE_URL}/api/v1/items/",
        json=item_payload,
        headers={"Authorization": f"Bearer {token1}"}
    )
    assert resp_item.status_code == 200, f"Failed to create item: {resp_item.text}"
    item_id = resp_item.json()["id"]

    # 4. Register second user
    resp2 = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json={
            "email": user2_email,
            "password": password,
            "full_name": "User Two"
        }
    )
    assert resp2.status_code == 200, f"Failed to register user 2: {resp2.text}"

    # 5. Get access token for second user
    resp_token2 = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={
            "username": user2_email,
            "password": password
        }
    )
    assert resp_token2.status_code == 200, f"Failed to get token for user 2: {resp_token2.text}"
    token2 = resp_token2.json()["access_token"]

    # 6. Attempt to read the created item using the second user's token
    resp_read = requests.get(
        f"{BASE_URL}/api/v1/items/{item_id}",
        headers={"Authorization": f"Bearer {token2}"}
    )

    # Assertions based on planned_assertions
    assert resp_read.status_code == 400, f"Expected status code 400, got {resp_read.status_code}"
    body = resp_read.json()
    assert "detail" in body, "Response body does not contain 'detail' field"
    assert body["detail"] == "Not enough permissions", f"Expected detail 'Not enough permissions', got '{body['detail']}'"
