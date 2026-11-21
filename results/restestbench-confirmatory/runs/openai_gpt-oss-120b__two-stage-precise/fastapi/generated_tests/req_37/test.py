import uuid

import requests

BASE_URL = "http://localhost:8000"


def test_update_nonexistent_user():
    # Authenticate as the system superuser
    login_response = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={
            "username": "admin@example.com",
            "password": "password123",
        },
    )
    login_response.raise_for_status()
    access_token = login_response.json().get("access_token")
    # Structural precondition: we must have obtained a token to continue
    assert access_token

    # Generate a UUID that is highly unlikely to exist in the system
    nonexistent_user_id = str(uuid.uuid4())

    # Attempt to update the non‑existent user
    update_response = requests.patch(
        f"{BASE_URL}/api/v1/users/{nonexistent_user_id}",
        json={"full_name": "Updated_full_name"},
        headers={"Authorization": f"Bearer {access_token}"},
    )
    # No further assertions are made, as the planned_assertions list is empty.
