import requests
import uuid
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
    assert resp.status_code == 200, f"Failed to register first user: {resp.text}"

    # 2. Obtain access token for first user
    resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={
            "username": first_user_email,
            "password": password
        }
    )
    assert resp.status_code == 200, f"Failed to login first user: {resp.text}"
    first_user_token = resp.json()["access_token"]

    # 3. Create an item using the first user's token
    item_payload = {
        "title": "Test Item",
        "description": "An item created by the first user"
    }
    resp = requests.post(
        f"{BASE_URL}/api/v1/items/",
        json=item_payload,
        headers={"Authorization": f"Bearer {first_user_token}"}
    )
    assert resp.status_code == 200, f"Failed to create item: {resp.text}"
    item_id = resp.json()["id"]

    # 4. Register second normal user
    resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json={
            "email": second_user_email,
            "password": password,
            "full_name": "Second User"
        }
    )
    assert resp.status_code == 200, f"Failed to register second user: {resp.text}"

    # 5. Obtain access token for second user
    resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={
            "username": second_user_email,
            "password": password
        }
    )
    assert resp.status_code == 200, f"Failed to login second user: {resp.text}"
    second_user_token = resp.json()["access_token"]

    # 6. Attempt to delete the item using the second user's token
    resp = requests.delete(
        f"{BASE_URL}/api/v1/items/{item_id}",
        headers={"Authorization": f"Bearer {second_user_token}"}
    )

    # Assertions based on planned_assertions
    assert resp.status_code == 400, f"Expected status code 400, got {resp.status_code}"
    
    body = resp.json()
    assert "detail" in body, "Response body does not contain 'detail' field"
    assert body["detail"] == "Not enough permissions", f"Expected detail 'Not enough permissions', got '{body['detail']}'"
