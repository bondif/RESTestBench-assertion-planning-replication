import requests
import uuid
import pytest

BASE_URL = "http://localhost:8000"


def test_update_user_email_conflict():
    # Generate unique emails to avoid conflicts with existing users
    unique_suffix = str(uuid.uuid4())
    email1 = f"user1_{unique_suffix}@example.com"
    email2 = f"user2_{unique_suffix}@example.com"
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

    # 2. Register second user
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

    # 3. Authenticate as superuser
    login_resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={
            "username": "admin@example.com",
            "password": "password123"
        }
    )
    assert login_resp.status_code == 200, f"Failed to login as superuser: {login_resp.text}"
    token_data = login_resp.json()
    access_token = token_data["access_token"]

    headers = {
        "Authorization": f"Bearer {access_token}"
    }

    # 4. Attempt to update first user's email to the second user's email
    update_resp = requests.patch(
        f"{BASE_URL}/api/v1/users/{user1_id}",
        headers=headers,
        json={
            "email": email2
        }
    )

    # 5. Verify response status is 409
    assert update_resp.status_code == 409, f"Expected 409, got {update_resp.status_code}: {update_resp.text}"

    # 6. Verify response body contains "detail" field equal to "User with this email already exists"
    body = update_resp.json()
    assert "detail" in body, f"Response body missing 'detail' field: {body}"
    assert body["detail"] == "User with this email already exists", f"Expected detail 'User with this email already exists', got '{body['detail']}'"
