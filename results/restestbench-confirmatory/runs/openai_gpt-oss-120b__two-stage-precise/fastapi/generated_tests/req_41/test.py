import uuid
import random
import string

import requests

BASE_URL = "http://localhost:8000"


def _random_string(length: int = 12) -> str:
    """Generate a random alphanumeric string."""
    chars = string.ascii_letters + string.digits
    return "".join(random.choice(chars) for _ in range(length))


def test_register_delete_and_verify_user():
    # ----------------------------------------------------------------------
    # 1. Register a new user (no authentication required)
    # ----------------------------------------------------------------------
    email = f"user_{uuid.uuid4()}@example.com"
    password = _random_string(12)  # password must be at least 8 chars

    register_payload = {
        "email": email,
        "password": password,
        # "full_name" is optional
    }

    register_resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json=register_payload,
    )
    # Structural precondition: response must be JSON and contain an "id"
    register_json = register_resp.json()
    assert isinstance(register_json, dict)
    assert "id" in register_json
    user_id = register_json["id"]

    # ----------------------------------------------------------------------
    # 2. Authenticate as the superuser to obtain an access token
    # ----------------------------------------------------------------------
    token_resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={
            "username": "admin@example.com",
            "password": "password123",
        },
    )
    token_json = token_resp.json()
    assert isinstance(token_json, dict)
    assert "access_token" in token_json
    access_token = token_json["access_token"]
    auth_headers = {"Authorization": f"Bearer {access_token}"}

    # ----------------------------------------------------------------------
    # 3. Delete the previously created user using the superuser token
    # ----------------------------------------------------------------------
    delete_resp = requests.delete(
        f"{BASE_URL}/api/v1/users/{user_id}",
        headers=auth_headers,
    )
    # No explicit assertions about status or body as per empty planned_assertions

    # ----------------------------------------------------------------------
    # 4. Verify the user was deleted by attempting to log in as that user
    # ----------------------------------------------------------------------
    login_deleted_resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={
            "username": email,
            "password": password,
        },
    )
    # No explicit assertions about the outcome; the request is made to ensure
    # the flow is exercised without imposing an oracle.
