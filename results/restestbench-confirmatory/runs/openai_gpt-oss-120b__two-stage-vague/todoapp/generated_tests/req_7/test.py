import pytest
import requests

BASE_URL = "http://localhost:5000"


def register_user(email: str, password: str) -> None:
    """Register a new user; raises for unexpected status codes."""
    resp = requests.post(
        f"{BASE_URL}/users/register",
        json={"email": email, "password": password},
        timeout=5,
    )
    # The spec defines 200 for success; any other code is unexpected for the test setup.
    resp.raise_for_status()


def login_user(email: str, password: str) -> str:
    """Login and return the JWT access token."""
    resp = requests.post(
        f"{BASE_URL}/users/login",
        json={"email": email, "password": password},
        timeout=5,
    )
    resp.raise_for_status()
    data = resp.json()
    # Structural precondition: the response must contain an access token.
    assert "accessToken" in data, "Login response missing accessToken"
    return data["accessToken"]


def delete_todo(token: str, todo_id: int) -> requests.Response:
    """Send a DELETE request for a specific todo ID."""
    headers = {"Authorization": f"Bearer {token}"}
    return requests.delete(f"{BASE_URL}/todos/{todo_id}", headers=headers, timeout=5)


def test_delete_nonexistent_todo_returns_404():
    """
    Deleting a non‑existent todo should return 404 Not Found.
    """
    # Arrange: create a fresh user and obtain an auth token.
    test_email = "pytest_user@example.com"
    test_password = "Secret123!"
    register_user(test_email, test_password)
    token = login_user(test_email, test_password)

    # Act: attempt to delete a todo ID that is highly unlikely to exist.
    non_existent_id = 999_999
    response = delete_todo(token, non_existent_id)

    # Assert: the API must respond with 404 per the requirement.
    assert response.status_code == 404
