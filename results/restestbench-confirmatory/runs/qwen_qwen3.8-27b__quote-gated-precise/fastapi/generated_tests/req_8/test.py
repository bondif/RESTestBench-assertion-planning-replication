import uuid
import requests
import pytest

BASE_URL = "http://localhost:8000"


def test_update_item_with_second_user_token_fails():
    # Generate unique emails to avoid conflicts
    unique_id = str(uuid.uuid4())
    email1 = f"user1_{unique_id}@example.com"
    email2 = f"user2_{unique_id}@example.com"
    password = "password123"

    # 1. Register first normal user
    resp1 = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json={
            "email": email1,
            "password": password,
            "full_name": "User One"
        }
    )
    assert resp1.status_code == 200, f"Failed to register user 1: {resp1.text}"

    # 2. Login first user to get access token
    login_data1 = {
        "username": email1,
        "password": password
    }
    resp_login1 = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data=login_data1
    )
    assert resp_login1.status_code == 200, f"Failed to login user 1: {resp_login1.text}"
    token1 = resp_login1.json()["access_token"]

    # 3. Create an item using the first user's token
    item_data = {
        "title": "Test Item",
        "description": "A test item"
    }
    headers1 = {
        "Authorization": f"Bearer {token1}"
    }
    resp_create_item = requests.post(
        f"{BASE_URL}/api/v1/items/",
        json=item_data,
        headers=headers1
    )
    assert resp_create_item.status_code == 200, f"Failed to create item: {resp_create_item.text}"
    item_id = resp_create_item.json()["id"]

    # 4. Register second normal user
    resp2 = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json={
            "email": email2,
            "password": password,
            "full_name": "User Two"
        }
    )
    assert resp2.status_code == 200, f"Failed to register user 2: {resp2.text}"

    # 5. Login second user to get access token
    login_data2 = {
        "username": email2,
        "password": password
    }
    resp_login2 = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data=login_data2
    )
    assert resp_login2.status_code == 200, f"Failed to login user 2: {resp_login2.text}"
    token2 = resp_login2.json()["access_token"]

    # 6. Attempt to update the first user's item using the second user's access token
    update_data = {
        "title": "Updated Item",
        "description": "Updated description"
    }
    headers2 = {
        "Authorization": f"Bearer {token2}"
    }
    resp_update = requests.put(
        f"{BASE_URL}/api/v1/items/{item_id}",
        json=update_data,
        headers=headers2
    )

    # 7. Verify that the update operation fails with HTTP status code 400
    assert resp_update.status_code == 400, f"Expected status code 400, got {resp_update.status_code}"

    # 8. Verify that the response body's detail field contains the value 'Not enough permissions'
    body = resp_update.json()
    assert "detail" in body, "Response body does not contain 'detail' field"
    assert body["detail"] == "Not enough permissions", f"Expected detail 'Not enough permissions', got '{body['detail']}'"
