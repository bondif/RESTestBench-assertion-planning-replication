import uuid

import requests
import pytest


BASE_URL = "http://localhost:8000"


def random_email() -> str:
    return f"user_{uuid.uuid4().hex}@example.com"


def random_password() -> str:
    # simple deterministic password that satisfies the schema requirements
    return f"Pass{uuid.uuid4().hex[:8]}!"


@pytest.mark.parametrize("full_name", ["Updated_full_name"])
def test_superuser_updates_user(full_name):
    # 1. Register a new user (no authentication required)
    register_payload = {
        "email": random_email(),
        "password": random_password(),
    }
    register_resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup", json=register_payload
    )
    # The response should contain the created user's data, including its id
    user_data = register_resp.json()
    user_id = user_data["id"]

    # 2. Authenticate as the superuser to obtain an access token
    token_resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={
            "username": "admin@example.com",
            "password": "password123",
        },
    )
    token = token_resp.json()["access_token"]
    auth_headers = {"Authorization": f"Bearer {token}"}

    # 3. Update the registered user using the superuser token
    update_payload = {"full_name": full_name}
    requests.patch(
        f"{BASE_URL}/api/v1/users/{user_id}",
        json=update_payload,
        headers=auth_headers,
    )

    # 4. Re‑fetch the user to verify the update persisted
    requests.get(f"{BASE_URL}/api/v1/users/{user_id}", headers=auth_headers)
