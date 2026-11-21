import pytest
import requests
import uuid

BASE_URL = "http://localhost:8000"


def test_update_user_email_conflict():
    # Generate unique emails to avoid conflicts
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
    assert resp1.status_code == 200
    user1_data = resp1.json()
    assert "id" in user1_data
    assert user1_data["email"] == email1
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
    assert resp2.status_code == 200
    user2_data = resp2.json()
    assert "id" in user2_data
    assert user2_data["email"] == email2
    user2_email = user2_data["email"]

    # 3. Authenticate as superuser
    login_resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={
            "username": "admin@example.com",
            "password": "password123"
        }
    )
    assert login_resp.status_code == 200
    token_data = login_resp.json()
    assert "access_token" in token_data
    access_token = token_data["access_token"]

    # 4. Attempt to update first user's email to second user's email
    headers = {
        "Authorization": f"Bearer {access_token}"
    }
    update_resp = requests.patch(
        f"{BASE_URL}/api/v1/users/{user1_id}",
        json={
            "email": user2_email
        },
        headers=headers
    )
    assert update_resp.status_code == 409

    # 5. Verify response body detail
    body = update_resp.json()
    assert "detail" in body
    assert body["detail"] == "User with this email already exists"
