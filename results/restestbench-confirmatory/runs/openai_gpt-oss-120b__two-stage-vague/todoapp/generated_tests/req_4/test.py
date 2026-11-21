import uuid

import pytest
import requests

BASE_URL = "http://localhost:5000"


def register_user(email: str, password: str) -> requests.Response:
    """Register a new user."""
    url = f"{BASE_URL}/users/register"
    payload = {"email": email, "password": password}
    return requests.post(url, json=payload)


def login_user(email: str, password: str) -> str:
    """Login and return the JWT access token."""
    url = f"{BASE_URL}/users/login"
    payload = {"email": email, "password": password}
    resp = requests.post(url, json=payload)
    assert resp.status_code == 200, f"Login failed: {resp.text}"
    data = resp.json()
    # The spec defines the token field name as `accessToken`
    return data["accessToken"]


@pytest.fixture(scope="function")
def auth_token() -> str:
    """Create a fresh user and obtain an auth token for the test."""
    # Use a unique email each run to avoid conflicts with existing data
    unique_email = f"user-{uuid.uuid4()}@example.com"
    password = "TestPassword123!"

    # Register the user
    reg_resp = register_user(unique_email, password)
    assert reg_resp.status_code == 200, f"Registration failed: {reg_resp.text}"

    # Log in and retrieve the token
    token = login_user(unique_email, password)
    return token


def test_get_nonexistent_todo_returns_404(auth_token: str):
    """
    When an authenticated user sends a GET request to /todos/{id}
    with an ID that does not exist, the API should respond with
    a 404 Not Found status.
    """
    # Choose an ID that is highly unlikely to exist.
    # Using a large integer reduces the chance of a collision.
    nonexistent_id = 999_999

    url = f"{BASE_URL}/todos/{nonexistent_id}"
    headers = {"Authorization": f"Bearer {auth_token}"}

    response = requests.get(url, headers=headers)

    # Planned assertion
    assert response.status_code == 404, (
        f"Expected 404 for non‑existent todo ID {nonexistent_id}, "
        f"got {response.status_code}"
    )
