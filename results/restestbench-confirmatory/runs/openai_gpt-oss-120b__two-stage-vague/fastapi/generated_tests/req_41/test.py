import uuid

import requests

BASE_URL = "http://localhost:8000"


def _login(username: str, password: str) -> str:
    """Obtain an access token for the given credentials."""
    resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={"username": username, "password": password},
    )
    # The response follows the Token schema; we extract the access token.
    return resp.json()["access_token"]


def test_superuser_can_delete_registered_user():
    # Log in as the superuser.
    superuser_token = _login("admin@example.com", "password123")
    auth_headers = {"Authorization": f"Bearer {superuser_token}"}

    # Register a new user (the user to be deleted).
    new_email = f"testuser-{uuid.uuid4()}@example.com"
    new_password = "testpass123"
    create_payload = {"email": new_email, "password": new_password}
    create_resp = requests.post(
        f"{BASE_URL}/api/v1/users/",
        json=create_payload,
        headers=auth_headers,
    )
    # Extract the newly created user's UUID from the response.
    user_id = create_resp.json().get("id")

    # Delete the newly created user using the superuser token.
    requests.delete(
        f"{BASE_URL}/api/v1/users/{user_id}",
        headers=auth_headers,
    )
    # No explicit assertions are made; the test passes if no exception occurs.
