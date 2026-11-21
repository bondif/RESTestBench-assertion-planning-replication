import pytest
import requests

BASE_URL = "http://localhost:5000"


def register_user(email: str, password: str) -> requests.Response:
    """Register a new user."""
    return requests.post(
        f"{BASE_URL}/users/register",
        json={"email": email, "password": password},
    )


def login_user(email: str, password: str) -> str:
    """Login and return the JWT access token."""
    resp = requests.post(
        f"{BASE_URL}/users/login",
        json={"email": email, "password": password},
    )
    assert resp.status_code == 200, "login should succeed"
    data = resp.json()
    # structural precondition: token must be present
    assert "accessToken" in data, "access token missing in login response"
    return data["accessToken"]


def create_todo(token: str, title: str) -> int:
    """Create a todo for the authenticated user and return its ID."""
    resp = requests.post(
        f"{BASE_URL}/todos",
        json={"title": title},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp.status_code == 201, "todo creation should succeed"
    todo = resp.json()
    # structural precondition: id must be present
    assert "id" in todo, "created todo should contain an id"
    return todo["id"]


def get_todo(token: str, todo_id: int) -> requests.Response:
    """Attempt to retrieve a specific todo."""
    return requests.get(
        f"{BASE_URL}/todos/{todo_id}",
        headers={"Authorization": f"Bearer {token}"},
    )


def test_user_cannot_access_another_users_todo():
    """
    A user must not be able to access a todo belonging to a different user.
    """

    # ----- Setup: two distinct users -----
    user1_email = "alice@example.com"
    user2_email = "bob@example.com"
    password = "Secret123!"

    # Register both users (ignore duplicate‑registration errors in case the test is re‑run)
    for email in (user1_email, user2_email):
        resp = register_user(email, password)
        # 200 = success, 400 = possibly already registered; both are acceptable for setup
        assert resp.status_code in (200, 400)

    # Login both users
    token_user1 = login_user(user1_email, password)
    token_user2 = login_user(user2_email, password)

    # ----- Exercise: user1 creates a todo -----
    todo_id = create_todo(token_user1, "User1's secret task")

    # ----- Verify: user2 cannot retrieve user1's todo -----
    resp = get_todo(token_user2, todo_id)

    # Expected behavior per requirement: access must be denied.
    # The API returns 404 when a todo is not found or not owned by the caller.
    assert resp.status_code == 404, "User2 should not be able to access User1's todo"
