import uuid
import requests
import pytest

BASE_URL = "http://localhost:8000"


def test_user_permission_denied_on_item_read():
    # Generate unique emails for the two users
    unique_id = str(uuid.uuid4())
    email1 = f"user1_{unique_id}@example.com"
    email2 = f"user2_{unique_id}@example.com"
    password = "password123"

    # 1. Register first user
    resp1 = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json={
            "email": email1,
            "password": password,
            "full_name": "User One"
        }
    )
    assert resp1.status_code == 200
    user1_data = resp1.json()
    assert "id" in user1_data
    assert "email" in user1_data

    # 2. Get access token for first user
    resp_token1 = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={
            "username": email1,
            "password": password
        }
    )
    assert resp_token1.status_code == 200
    token1_data = resp_token1.json()
    assert "access_token" in token1_data
    access_token1 = token1_data["access_token"]

    # 3. Create an item with the first user's token
    headers1 = {
        "Authorization": f"Bearer {access_token1}"
    }
    resp_item = requests.post(
        f"{BASE_URL}/api/v1/items/",
        headers=headers1,
        json={
            "title": "Test Item",
            "description": "A test item"
        }
    )
    assert resp_item.status_code == 200
    item_data = resp_item.json()
    assert "id" in item_data
    assert "title" in item_data
    assert "owner_id" in item_data
    item_id = item_data["id"]

    # 4. Register second user
    resp2 = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json={
            "email": email2,
            "password": password,
            "full_name": "User Two"
        }
    )
    assert resp2.status_code == 200
    user2_data = resp2.json()
    assert "id" in user2_data
    assert "email" in user2_data

    # 5. Get access token for second user
    resp_token2 = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={
            "username": email2,
            "password": password
        }
    )
    assert resp_token2.status_code == 200
    token2_data = resp_token2.json()
    assert "access_token" in token2_data
    access_token2 = token2_data["access_token"]

    # 6. Attempt to read the item with the second user's token
    headers2 = {
        "Authorization": f"Bearer {access_token2}"
    }
    resp_read = requests.get(
        f"{BASE_URL}/api/v1/items/{item_id}",
        headers=headers2
    )
    assert resp_read.status_code == 400
    read_data = resp_read.json()
    assert "detail" in read_data
    assert read_data["detail"] == "Not enough permissions"
