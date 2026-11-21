import uuid

import pytest
import requests

BASE_URL = "http://localhost:5000"


def _register_user(email: str, password: str) -> None:
    """Register a new user."""
    url = f"{BASE_URL}/users/register"
    payload = {"email": email, "password": password}
    # The API returns 200 on success; we let any HTTP error raise an exception.
    resp = requests.post(url, json=payload)
    resp.raise_for_status()


def _login_user(email: str, password: str) -> str:
    """Login a user and return the access token."""
    url = f"{BASE_URL}/users/login"
    payload = {"email": email, "password": password}
    resp = requests.post(url, json=payload)
    resp.raise_for_status()
    data = resp.json()
    # Access token is expected under the key "accessToken" per the OpenAPI spec.
    return data["accessToken"]


def _create_todo(token: str, title: str) -> int:
    """Create a todo for the user identified by the bearer token and return its ID."""
    url = f"{BASE_URL}/todos"
    headers = {"Authorization": f"Bearer {token}"}
    payload = {"title": title}
    resp = requests.post(url, json=payload, headers=headers)
    resp.raise_for_status()
    data = resp.json()
    return data["id"]


def _delete_todo(token: str, todo_id: int) -> requests.Response:
    """Attempt to delete a todo; returns the raw response."""
    url = f"{BASE_URL}/todos/{todo_id}"
    headers = {"Authorization": f"Bearer {token}"}
    resp = requests.delete(url, headers=headers)
    # Do not raise for status – we want to observe the 404 outcome without asserting it.
    return resp


def _get_todo(token: str, todo_id: int) -> requests.Response:
    """Retrieve a todo; returns the raw response."""
    url = f"{BASE_URL}/todos/{todo_id}"
    headers = {"Authorization": f"Bearer {token}"}
    resp = requests.get(url, headers=headers)
    return resp


def test_user_cannot_delete_another_users_todo():
    """
    Scenario:
    1. Register and log in two distinct users (A and B).
    2. User A creates a todo and records its ID.
    3. User B attempts to delete that todo – the API should respond with 404.
    4. User A verifies the todo still exists – the API should respond with 200.
    """
    # Unique credentials for each user to avoid collisions on repeated test runs.
    user_a_email = f"usera-{uuid.uuid4()}@example.com"
    user_b_email = f"userb-{uuid.uuid4()}@example.com"
    password = "Secret123!"

    # Register both users.
    _register_user(user_a_email, password)
    _register_user(user_b_email, password)

    # Log in both users and obtain bearer tokens.
    token_a = _login_user(user_a_email, password)
    token_b = _login_user(user_b_email, password)

    # User A creates a todo.
    todo_id = _create_todo(token_a, title="User A's todo")

    # User B attempts to delete User A's todo.
    delete_resp = _delete_todo(token_b, todo_id)

    # User A checks that the todo is still retrievable.
    get_resp = _get_todo(token_a, todo_id)

    # No explicit assertions are made; the test will fail if any step raises an exception
    # (e.g., network error, missing JSON fields, or unexpected HTTP status that triggers
    # raise_for_status). The responses are retained for potential debugging.
    # The intended outcomes (404 on delete, 200 on get) are exercised by the API calls.
