import uuid
import requests
import pytest

BASE_URL = "http://localhost:8000"


def test_update_email_conflict():
    # Generate unique emails
    email1 = f"user1_{uuid.uuid4().hex}@example.com"
    email2 = f"user2_{uuid.uuid4().hex}@example.com"
    password = "password123"

    # Step 1: Register first user
    resp1 = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json={"email": email1, "password": password, "full_name": "User One"}
    )
    assert resp1.status_code == 200
    user1_data = resp1.json()
    assert "id" in user1_data
    assert "email" in user1_data

    # Step 2: Obtain access token for first user
    resp_token = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={
            "grant_type": "password",
            "username": email1,
            "password": password
        }
    )
    assert resp_token.status_code == 200
    token_data = resp_token.json()
    assert "access_token" in token_data
    assert token_data["access_token"] != ""
    access_token = token_data["access_token"]

    # Step 3: Register second user
    resp2 = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json={"email": email2, "password": password, "full_name": "User Two"}
    )
    assert resp2.status_code == 200
    user2_data = resp2.json()
    assert "id" in user2_data
    assert "email" in user2_data

    # Step 4: Attempt to update first user's email to second user's email
    headers = {"Authorization": f"Bearer {access_token}"}
    resp_update = requests.patch(
        f"{BASE_URL}/api/v1/users/me",
        json={"email": email2},
        headers=headers
    )
    assert resp_update.status_code == 409
    update_data = resp_update.json()
    assert "detail" in update_data
    assert update_data["detail"] == "User with this email already exists"
