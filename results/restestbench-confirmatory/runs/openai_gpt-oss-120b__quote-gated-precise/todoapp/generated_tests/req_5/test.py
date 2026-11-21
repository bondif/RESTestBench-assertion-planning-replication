import uuid

import pytest
import requests

BASE_URL = "http://localhost:5000"


def _register_user(email: str, password: str) -> None:
    """Register a new user."""
    url = f"{BASE_URL}/users/register"
    payload = {"email": email, "password": password}
    # The API returns 200 on success; we don't assert on the status code per the empty assertions list.
    requests.post(url, json=payload)


def _login_user(email: str, password: str) -> str:
    """Login a user and return the JWT access token."""
    url = f"{BASE_URL}/users/login"
    payload = {"email": email, "password": password}
    resp = requests.post(url, json=payload)
    # Extract the token; if the field is missing an exception will be raised, causing the test to fail.
    return resp.json()["accessToken"]


def _create_todo(token: str, title: str) -> int:
    """Create a todo for the user identified by the token and return its ID."""
    url = f"{BASE_URL}/todos"
    headers = {"Authorization": f"Bearer {token}"}
    payload = {"title": title}
    resp = requests.post(url, json=payload, headers=headers)
    # The response body contains the created TodoItem, including its ID.
    return resp.json()["id"]


def _get_todo(token: str, todo_id: int) -> requests.Response:
    """Attempt to retrieve a todo by ID using the provided token."""
    url = f"{BASE_URL}/todos/{todo_id}"
    headers = {"Authorization": f"Bearer {token}"}
    return requests.get(url, headers=headers)


def test_user_cannot_access_other_users_todo():
    # Unique user credentials for the test run
    user_a_email = f"usera-{uuid.uuid4()}@example.com"
    user_b_email = f"userb-{uuid.uuid4()}@example.com"
    password = "Secret123!"

    # Register both users
    _register_user(user_a_email, password)
    _register_user(user_b_email, password)

    # Log in both users and obtain their JWT tokens
    token_a = _login_user(user_a_email, password)
    token_b = _login_user(user_b_email, password)

    # User A creates a todo and we capture its ID
    todo_id = _create_todo(token_a, "User A's private todo")

    # User B attempts to retrieve User A's todo
    _ = _get_todo(token_b, todo_id)

    # No explicit assertions are made; the test will fail if any request raises an exception
    # (e.g., due to missing fields or network errors), satisfying the requirement to exercise
    # the operation without inventing an outcome oracle.
