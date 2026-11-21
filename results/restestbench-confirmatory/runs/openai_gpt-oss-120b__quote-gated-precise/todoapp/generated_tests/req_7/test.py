import uuid

import pytest
import requests

BASE_URL = "http://localhost:5000"


def _register_user(email: str, password: str) -> requests.Response:
    """Register a new user."""
    return requests.post(
        f"{BASE_URL}/users/register",
        json={"email": email, "password": password},
    )


def _login_user(email: str, password: str) -> requests.Response:
    """Login and obtain an access token."""
    return requests.post(
        f"{BASE_URL}/users/login",
        json={"email": email, "password": password},
    )


def _delete_todo(todo_id: int, token: str) -> requests.Response:
    """Attempt to delete a todo."""
    headers = {"Authorization": f"Bearer {token}"}
    return requests.delete(f"{BASE_URL}/todos/{todo_id}", headers=headers)


def test_delete_nonexistent_todo_returns_404():
    """
    Register a user, log in to obtain an access token, then attempt to delete a
    non‑existent todo (ID 99999). Verify that the response status code is 404.
    """
    # ---- Arrange -----------------------------------------------------------
    email = f"test-{uuid.uuid4()}@example.com"
    password = "Password123!"

    # Register the user (precondition for login)
    reg_resp = _register_user(email, password)
    assert reg_resp.status_code == 200, "User registration should succeed"

    # Log in to obtain the JWT access token
    login_resp = _login_user(email, password)
    assert login_resp.status_code == 200, "Login should succeed"
    login_json = login_resp.json()
    assert "accessToken" in login_json, "Login response must contain an access token"
    token = login_json["accessToken"]

    # ---- Act ---------------------------------------------------------------
    delete_resp = _delete_todo(99999, token)

    # ---- Assert ------------------------------------------------------------
    # Expected behavior from the requirement / planned assertions
    assert delete_resp.status_code == 404, "Deleting a non‑existent todo must return 404"
