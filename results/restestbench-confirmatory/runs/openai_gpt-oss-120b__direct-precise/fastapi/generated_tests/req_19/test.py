import re
import uuid

import pytest
import requests

BASE_URL = "http://localhost:8000"


def is_valid_uuid(val: str) -> bool:
    try:
        uuid.UUID(val)
        return True
    except Exception:
        return False


def test_private_user_creation_and_superuser_retrieval():
    # 1. Create a new user via the private endpoint
    create_payload = {
        "email": "pollo@listo.com",
        "password": "password123",
        "full_name": "Pollo Listo",
    }
    create_resp = requests.post(
        f"{BASE_URL}/api/v1/private/users/",
        json=create_payload,
        timeout=10,
    )
    assert create_resp.status_code == 200, f"Unexpected status {create_resp.status_code}"
    create_json = create_resp.json()
    # Verify response structure
    assert isinstance(create_json, dict), "Response is not a JSON object"
    assert "id" in create_json, "'id' not present in response"
    assert "email" in create_json, "'email' not present in response"
    assert "full_name" in create_json, "'full_name' not present in response"
    # Verify field values
    user_id = create_json["id"]
    assert isinstance(user_id, str) and is_valid_uuid(user_id), "Invalid UUID for 'id'"
    assert create_json["email"] == create_payload["email"]
    assert create_json["full_name"] == create_payload["full_name"]

    # 2. Authenticate as superuser to obtain an access token
    token_payload = {
        "username": "admin@example.com",
        "password": "password123",
    }
    token_resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data=token_payload,
        timeout=10,
    )
    assert token_resp.status_code == 200, f"Token request failed with {token_resp.status_code}"
    token_json = token_resp.json()
    assert isinstance(token_json, dict), "Token response is not a JSON object"
    assert "access_token" in token_json, "'access_token' missing in token response"
    access_token = token_json["access_token"]
    assert isinstance(access_token, str) and len(access_token) > 0, "Invalid access token"

    # 3. Retrieve the created user by ID using the superuser token
    headers = {"Authorization": f"Bearer {access_token}"}
    get_resp = requests.get(
        f"{BASE_URL}/api/v1/users/{user_id}",
        headers=headers,
        timeout=10,
    )
    assert get_resp.status_code == 200, f"Get user failed with {get_resp.status_code}"
    get_json = get_resp.json()
    assert isinstance(get_json, dict), "Get user response is not a JSON object"
    # Verify expected fields and values
    assert get_json.get("id") == user_id, "Returned user ID does not match"
    assert get_json.get("email") == create_payload["email"], "Email does not match"
    assert get_json.get("full_name") == create_payload["full_name"], "Full name does not match"
    # Additional type checks
    assert isinstance(get_json.get("email"), str)
    assert isinstance(get_json.get("full_name"), (str, type(None)))
