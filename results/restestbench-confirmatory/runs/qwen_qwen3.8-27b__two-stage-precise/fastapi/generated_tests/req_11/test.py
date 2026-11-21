import uuid
import requests
import pytest

BASE_URL = "http://localhost:8000"


def test_delete_item_insufficient_permissions():
    # Generate unique emails to avoid conflicts
    unique_id = str(uuid.uuid4())
    first_user_email = f"first_user_{unique_id}@example.com"
    second_user_email = f"second_user_{unique_id}@example.com"
    password = "password123"

    # 1. Register first user
    resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json={
            "email": first_user_email,
            "password": password,
            "full_name": "First User"
        }
    )
    assert resp.status_code == 200
    first_user_data = resp.json()
    assert "id" in first_user_data
    assert "email" in first_user_data

    # 2. Obtain access token for first user
    resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={
            "username": first_user_email,
            "password": password
        }
    )
    assert resp.status_code == 200
    token_data = resp.json()
    assert "access_token" in token_data
    first_user_token = token_data["access_token"]

    # 3. Create an item using first user's token
    headers = {"Authorization": f"Bearer {first_user_token}"}
    resp = requests.post(
        f"{BASE_URL}/api/v1/items/",
        json={
            "title": "Test Item",
            "description": "A test item"
        },
        headers=headers
    )
    assert resp.status_code == 200
    item_data = resp.json()
    assert "id" in item_data
    assert "title" in item_data
    assert "owner_id" in item_data
    item_id = item_data["id"]

    # 4. Register second normal user
    resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json={
            "email": second_user_email,
            "password": password,
            "full_name": "Second User"
        }
    )
    assert resp.status_code == 200
    second_user_data = resp.json()
    assert "id" in second_user_data
    assert "email" in second_user_data

    # 5. Obtain access token for second user
    resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={
            "username": second_user_email,
            "password": password
        }
    )
    assert resp.status_code == 200
    token_data = resp.json()
    assert "access_token" in token_data
    second_user_token = token_data["access_token"]

    # 6. Attempt to delete the item using second user's token
    headers = {"Authorization": f"Bearer {second_user_token}"}
    resp = requests.delete(
        f"{BASE_URL}/api/v1/items/{item_id}",
        headers=headers
    )
    assert resp.status_code == 400

    # 7. Verify response body contains 'detail' field with value 'Not enough permissions'
    body = resp.json()
    assert "detail" in body
    assert body["detail"] == "Not enough permissions"
