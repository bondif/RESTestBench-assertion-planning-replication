import uuid

import pytest
import requests


BASE_URL = "http://localhost:8000"


def test_duplicate_user_creation_returns_400_and_no_id_field():
    # ------------------------------------------------------------------
    # 1. Authenticate as superuser to obtain an access token
    # ------------------------------------------------------------------
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_data = {
        "username": "admin@example.com",
        "password": "password123",
    }
    login_resp = requests.post(login_url, data=login_data)
    # structural precondition: login must succeed and return a token
    assert login_resp.status_code == 200
    token = login_resp.json().get("access_token")
    assert token  # token must be present

    auth_headers = {"Authorization": f"Bearer {token}"}

    # ------------------------------------------------------------------
    # 2. Create a new user (first creation)
    # ------------------------------------------------------------------
    create_user_url = f"{BASE_URL}/api/v1/users/"
    unique_email = f"user-{uuid.uuid4()}@example.com"
    user_payload = {
        "email": unique_email,
        "password": "StrongPass!23",
    }
    first_resp = requests.post(
        create_user_url, json=user_payload, headers=auth_headers
    )
    # structural precondition: first creation should succeed
    assert first_resp.status_code == 200

    # ------------------------------------------------------------------
    # 3. Attempt to create another user with the same email/password
    # ------------------------------------------------------------------
    duplicate_resp = requests.post(
        create_user_url, json=user_payload, headers=auth_headers
    )

    # ------------------------------------------------------------------
    # Planned assertions
    # ------------------------------------------------------------------
    # 1) The duplicate-creation attempt should return HTTP status 400.
    assert duplicate_resp.status_code == 400

    # 2) The response body of the duplicate-creation attempt must not include an '_id' field.
    try:
        body = duplicate_resp.json()
    except ValueError:
        body = {}
    assert "_id" not in body
