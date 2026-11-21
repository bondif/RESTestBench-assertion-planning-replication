import uuid

import pytest
import requests

BASE_URL = "http://localhost:8000"


def test_admin_can_retrieve_registered_user():
    # 1. Admin obtains an access token
    token_resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={
            "username": "admin@example.com",
            "password": "password123",
        },
    )
    assert token_resp.status_code == 200
    token_json = token_resp.json()
    assert "access_token" in token_json
    admin_token = token_json["access_token"]
    auth_headers = {"Authorization": f"Bearer {admin_token}"}

    # 2. Register a new user (using the private endpoint that does not require auth)
    unique_email = f"user-{uuid.uuid4()}@example.com"
    user_payload = {
        "email": unique_email,
        "password": "StrongPass123!",
        "full_name": "Test User",
    }
    create_resp = requests.post(
        f"{BASE_URL}/api/v1/private/users/",
        json=user_payload,
    )
    assert create_resp.status_code == 200
    created_user = create_resp.json()
    # Ensure the response contains the fields required by UserPublic schema
    assert "id" in created_user
    assert "email" in created_user
    user_id = created_user["id"]
    user_email = created_user["email"]

    # 3. Retrieve the user by ID using the admin token
    get_resp = requests.get(
        f"{BASE_URL}/api/v1/users/{user_id}",
        headers=auth_headers,
    )
    assert get_resp.status_code == 200
    retrieved_user = get_resp.json()
    # Conformity to UserPublic schema (required fields)
    assert "id" in retrieved_user
    assert "email" in retrieved_user
    # The retrieved user should have the same email as the one we registered
    assert retrieved_user["email"] == user_email
    # (Optionally) the IDs should also match
    assert retrieved_user["id"] == user_id
