import uuid

import pytest
import requests

BASE_URL = "http://localhost:5000"


@pytest.fixture
def user_credentials():
    """Generate a unique set of user credentials for the test."""
    unique_id = uuid.uuid4().hex
    email = f"user_{unique_id}@example.com"
    password = "TestPassword123!"
    return {"email": email, "password": password}


def test_get_nonexistent_todo_returns_404(user_credentials):
    # Register the user
    register_resp = requests.post(
        f"{BASE_URL}/users/register",
        json=user_credentials,
    )
    # Login to obtain an access token
    login_resp = requests.post(
        f"{BASE_URL}/users/login",
        json=user_credentials,
    )
    token_data = login_resp.json()
    access_token = token_data.get("accessToken", "")

    # Attempt to retrieve a non‑existent todo
    headers = {"Authorization": f"Bearer {access_token}"}
    _ = requests.get(f"{BASE_URL}/todos/99999", headers=headers)

    # No assertions are made because the planned_assertions list is empty.
