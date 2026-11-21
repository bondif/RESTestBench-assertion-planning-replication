import uuid

import pytest
import requests


BASE_URL = "http://localhost:8000"


def test_create_user_as_superuser():
    # Step 1: Authenticate as superuser to obtain access token
    token_url = f"{BASE_URL}/api/v1/login/access-token"
    auth_payload = {
        "username": "admin@example.com",
        "password": "password123",
    }
    token_response = requests.post(token_url, data=auth_payload)
    assert token_response.status_code == 200, f"Token request failed: {token_response.text}"
    token_json = token_response.json()
    assert "access_token" in token_json, "access_token missing in token response"
    access_token = token_json["access_token"]
    assert isinstance(access_token, str) and access_token, "access_token is not a non‑empty string"

    # Step 2: Create a new user with a random email
    create_user_url = f"{BASE_URL}/api/v1/users/"
    random_email = f"test_{uuid.uuid4().hex}@example.com"
    user_payload = {
        "email": random_email,
        "password": "StrongPass123!",
    }
    headers = {"Authorization": f"Bearer {access_token}"}
    create_response = requests.post(create_user_url, json=user_payload, headers=headers)

    # Verify response status is in the 200‑299 range
    assert 200 <= create_response.status_code < 300, (
        f"Create user failed with status {create_response.status_code}: {create_response.text}"
    )

    # Verify response body structure and content
    user_json = create_response.json()
    # email field matches the generated email
    assert "email" in user_json, "Response missing 'email' field"
    assert user_json["email"] == random_email, "Email in response does not match the created email"
    # id field is present and is a string (UUID)
    assert "id" in user_json, "Response missing 'id' field"
    assert isinstance(user_json["id"], str) and user_json["id"], "'id' is not a non‑empty string"
    # is_active field is present and true
    assert "is_active" in user_json, "Response missing 'is_active' field"
    assert isinstance(user_json["is_active"], bool), "'is_active' is not a boolean"
    assert user_json["is_active"] is True, "'is_active' is not True"
