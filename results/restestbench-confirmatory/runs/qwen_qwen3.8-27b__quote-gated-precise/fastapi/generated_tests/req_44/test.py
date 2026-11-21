import uuid
import requests
import pytest

BASE_URL = "http://localhost:8000"


def test_normal_user_cannot_delete_other_user():
    # Generate unique emails to avoid conflicts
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
    assert resp1.status_code == 200, f"Failed to register user 1: {resp1.text}"
    user1_data = resp1.json()
    user1_id = user1_data["id"]

    # 2. Authenticate first user to get access token
    login_resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={
            "username": email1,
            "password": password
        }
    )
    assert login_resp.status_code == 200, f"Failed to login user 1: {login_resp.text}"
    token_data = login_resp.json()
    access_token = token_data["access_token"]

    # 3. Register second user
    resp2 = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json={
            "email": email2,
            "password": password,
            "full_name": "User Two"
        }
    )
    assert resp2.status_code == 200, f"Failed to register user 2: {resp2.text}"
    user2_data = resp2.json()
    user2_id = user2_data["id"]

    # 4. Attempt to delete second user using first user's token
    delete_resp = requests.delete(
        f"{BASE_URL}/api/v1/users/{user2_id}",
        headers={
            "Authorization": f"Bearer {access_token}"
        }
    )

    # Assertions based on planned_assertions
    # 1. Verify the response status is 403
    assert delete_resp.status_code == 403, f"Expected 403, got {delete_resp.status_code}: {delete_resp.text}"

    # 2. Verify the response JSON contains a 'detail' field equal to "The user doesn't have enough privileges"
    delete_json = delete_resp.json()
    assert "detail" in delete_json, f"Response JSON missing 'detail' field: {delete_json}"
    assert delete_json["detail"] == "The user doesn't have enough privileges", \
        f"Expected detail 'The user doesn't have enough privileges', got '{delete_json['detail']}'"

    # 3. Verify the second user still exists by logging in as that user
    login_resp2 = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={
            "username": email2,
            "password": password
        }
    )
    assert login_resp2.status_code == 200, f"Failed to login user 2, user might have been deleted: {login_resp2.text}"
