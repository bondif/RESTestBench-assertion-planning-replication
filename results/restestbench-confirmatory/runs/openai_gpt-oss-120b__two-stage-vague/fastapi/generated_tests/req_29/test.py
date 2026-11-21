import uuid
import random
import string

import requests

BASE_URL = "http://localhost:8000"


def _random_email() -> str:
    """Generate a random email address for testing."""
    rand_str = "".join(random.choices(string.ascii_lowercase + string.digits, k=12))
    return f"{rand_str}@example.com"


def test_user_can_update_self():
    # ------------------------------------------------------------------
    # 1. Register a new user (no authentication required)
    # ------------------------------------------------------------------
    signup_payload = {
        "email": _random_email(),
        "password": "TestPass123!",  # meets min length 8
        "full_name": "Initial Name",
    }
    signup_resp = requests.post(f"{BASE_URL}/api/v1/users/signup", json=signup_payload)
    assert signup_resp.status_code == 200, "User registration should succeed"

    # ------------------------------------------------------------------
    # 2. Obtain an access token via login
    # ------------------------------------------------------------------
    token_resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={
            "username": signup_payload["email"],
            "password": signup_payload["password"],
        },
    )
    assert token_resp.status_code == 200, "Login should succeed"
    token_data = token_resp.json()
    access_token = token_data["access_token"]
    auth_headers = {"Authorization": f"Bearer {access_token}"}

    # ------------------------------------------------------------------
    # 3. PATCH /api/v1/users/me with updated full_name and a new random email
    # ------------------------------------------------------------------
    new_email = _random_email()
    update_payload = {"full_name": "Updated Name", "email": new_email}
    patch_resp = requests.patch(
        f"{BASE_URL}/api/v1/users/me", json=update_payload, headers=auth_headers
    )
    # Planned assertion 1
    assert patch_resp.status_code == 200, "PATCH should return 200"
    patch_json = patch_resp.json()
    assert patch_json.get("full_name") == "Updated Name", "full_name should be updated"
    assert patch_json.get("email") == new_email, "email should be updated"

    # ------------------------------------------------------------------
    # 4. GET /api/v1/users/me and verify the changes persisted
    # ------------------------------------------------------------------
    get_resp = requests.get(f"{BASE_URL}/api/v1/users/me", headers=auth_headers)
    # Planned assertion 2
    assert get_resp.status_code == 200, "GET should return 200"
    get_json = get_resp.json()
    assert get_json.get("full_name") == "Updated Name", "full_name should match updated value"
    assert get_json.get("email") == new_email, "email should match the one sent in PATCH"
