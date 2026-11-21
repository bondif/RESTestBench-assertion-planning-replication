import uuid

import requests
import pytest

BASE_URL = "http://localhost:5000"


@pytest.fixture(scope="function")
def user_credentials():
    """Generate a unique email/password pair for each test run."""
    unique_id = uuid.uuid4().hex
    email = f"user_{unique_id}@example.com"
    password = "Password123!"
    return {"email": email, "password": password}


def test_register_login_create_delete_todo(user_credentials):
    # Register the user
    register_resp = requests.post(
        f"{BASE_URL}/users/register",
        json=user_credentials,
    )
    # Login to obtain a JWT access token
    login_resp = requests.post(
        f"{BASE_URL}/users/login",
        json=user_credentials,
    )
    token = login_resp.json().get("accessToken")
    auth_headers = {"Authorization": f"Bearer {token}"}

    # Create a todo with the required title
    create_resp = requests.post(
        f"{BASE_URL}/todos",
        json={"title": "Todo to Delete"},
        headers=auth_headers,
    )
    todo_id = create_resp.json().get("id")

    # Delete the created todo
    requests.delete(
        f"{BASE_URL}/todos/{todo_id}",
        headers=auth_headers,
    )

    # Attempt to retrieve the deleted todo
    requests.get(
        f"{BASE_URL}/todos/{todo_id}",
        headers=auth_headers,
    )
