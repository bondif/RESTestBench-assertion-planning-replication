import uuid

import pytest
import requests


BASE_URL = "http://localhost:8000"


def test_registered_user_can_delete_own_account():
    # ---------- 1. Register a new user ----------
    signup_url = f"{BASE_URL}/api/v1/users/signup"
    email = f"test-{uuid.uuid4()}@example.com"
    password = "TestPass123!"
    signup_payload = {
        "email": email,
        "password": password,
        "full_name": "Test User",
    }

    signup_resp = requests.post(signup_url, json=signup_payload)
    assert signup_resp.status_code == 200, "User registration should succeed"

    signup_json = signup_resp.json()
    # Claim: UserPublic response containing the new user's ID
    assert isinstance(signup_json, dict), "Signup response must be a JSON object"
    assert "id" in signup_json, "UserPublic must contain an 'id' field"
    assert isinstance(signup_json["id"], str) and signup_json["id"], "User ID must be a non‑empty string"

    # ---------- 2. Obtain an access token ----------
    token_url = f"{BASE_URL}/api/v1/login/access-token"
    token_payload = {
        "username": email,
        "password": password,
        # 'grant_type' defaults to "password" per spec; omitted is acceptable
    }

    token_resp = requests.post(token_url, data=token_payload)
    assert token_resp.status_code == 200, "Token request should succeed"

    token_json = token_resp.json()
    # Claim: Token response containing an access token
    assert isinstance(token_json, dict), "Token response must be a JSON object"
    assert "access_token" in token_json, "Token response must contain 'access_token'"
    access_token = token_json["access_token"]
    assert isinstance(access_token, str) and access_token, "Access token must be a non‑empty string"

    # ---------- 3. Delete the user’s own account ----------
    delete_url = f"{BASE_URL}/api/v1/users/me"
    headers = {"Authorization": f"Bearer {access_token}"}

    delete_resp = requests.delete(delete_url, headers=headers)
    assert delete_resp.status_code == 200, "Delete request should succeed"

    delete_json = delete_resp.json()
    # Claim: Message response indicating successful deletion
    assert isinstance(delete_json, dict), "Delete response must be a JSON object"
    assert "message" in delete_json, "Delete response must contain a 'message' field"
    assert isinstance(delete_json["message"], str) and delete_json["message"], "Message must be a non‑empty string"
