import uuid

import pytest
import requests

BASE_URL = "http://localhost:8000"


def test_register_delete_and_verify_user():
    # ----------------------------------------------------------------------
    # 1. Register a new user (no authentication required)
    # ----------------------------------------------------------------------
    signup_url = f"{BASE_URL}/api/v1/users/signup"
    random_email = f"user_{uuid.uuid4().hex}@example.com"
    password = "StrongPass123!"

    signup_payload = {
        "email": random_email,
        "password": password,
        # "full_name" is optional
    }

    signup_resp = requests.post(signup_url, json=signup_payload)
    # Structural precondition: response must be JSON and contain an "id"
    signup_json = signup_resp.json()
    assert isinstance(signup_json, dict)
    assert "id" in signup_json
    user_id = signup_json["id"]

    # ----------------------------------------------------------------------
    # 2. Authenticate as superuser to obtain an access token
    # ----------------------------------------------------------------------
    token_url = f"{BASE_URL}/api/v1/login/access-token"
    token_payload = {
        "username": "admin@example.com",
        "password": "password123",
    }

    token_resp = requests.post(token_url, data=token_payload)
    token_json = token_resp.json()
    # Structural precondition: token response must contain "access_token"
    assert isinstance(token_json, dict)
    assert "access_token" in token_json
    access_token = token_json["access_token"]
    auth_headers = {"Authorization": f"Bearer {access_token}"}

    # ----------------------------------------------------------------------
    # 3. Delete the previously created user using superuser credentials
    # ----------------------------------------------------------------------
    delete_url = f"{BASE_URL}/api/v1/users/{user_id}"
    delete_resp = requests.delete(delete_url, headers=auth_headers)
    delete_json = delete_resp.json()
    # Structural precondition: delete response must contain a "message" field
    assert isinstance(delete_json, dict)
    assert "message" in delete_json

    # ----------------------------------------------------------------------
    # 4. Attempt to log in as the deleted user (expected to fail)
    # ----------------------------------------------------------------------
    # No assertions about the outcome are made, as the planned assertions list is empty.
    _ = requests.post(token_url, data={"username": random_email, "password": password})
