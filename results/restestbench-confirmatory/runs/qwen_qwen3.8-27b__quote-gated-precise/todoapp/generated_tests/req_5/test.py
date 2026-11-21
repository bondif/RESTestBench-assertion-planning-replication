import pytest
import requests
import uuid

BASE_URL = "http://localhost:5000"


def test_userb_cannot_access_usera_todo():
    # Generate unique email addresses to avoid conflicts
    unique_id = str(uuid.uuid4())
    user_a_email = f"userA_{unique_id}@example.com"
    user_b_email = f"userB_{unique_id}@example.com"
    password = "SecurePass123!"

    # Register UserA
    resp_a_register = requests.post(
        f"{BASE_URL}/users/register",
        json={"email": user_a_email, "password": password}
    )
    assert resp_a_register.status_code == 200, f"UserA registration failed: {resp_a_register.text}"

    # Register UserB
    resp_b_register = requests.post(
        f"{BASE_URL}/users/register",
        json={"email": user_b_email, "password": password}
    )
    assert resp_b_register.status_code == 200, f"UserB registration failed: {resp_b_register.text}"

    # Login UserA
    resp_a_login = requests.post(
        f"{BASE_URL}/users/login",
        json={"email": user_a_email, "password": password}
    )
    assert resp_a_login.status_code == 200, f"UserA login failed: {resp_a_login.text}"
    token_a = resp_a_login.json().get("accessToken")
    assert token_a, "UserA access token not found in response"

    # Login UserB
    resp_b_login = requests.post(
        f"{BASE_URL}/users/login",
        json={"email": user_b_email, "password": password}
    )
    assert resp_b_login.status_code == 200, f"UserB login failed: {resp_b_login.text}"
    token_b = resp_b_login.json().get("accessToken")
    assert token_b, "UserB access token not found in response"

    # UserA creates a todo
    todo_title = f"Test Todo {unique_id}"
    resp_create_todo = requests.post(
        f"{BASE_URL}/todos",
        json={"title": todo_title, "isComplete": False},
        headers={"Authorization": f"Bearer {token_a}"}
    )
    assert resp_create_todo.status_code == 201, f"Todo creation failed: {resp_create_todo.text}"
    todo_data = resp_create_todo.json()
    todo_id = todo_data.get("id")
    assert todo_id is not None, "Todo ID not found in creation response"

    # UserB tries to access UserA's todo
    resp_get_todo = requests.get(
        f"{BASE_URL}/todos/{todo_id}",
        headers={"Authorization": f"Bearer {token_b}"}
    )

    # Planned assertion: UserB receives a 404 Not Found status
    assert resp_get_todo.status_code == 404, f"Expected 404 but got {resp_get_todo.status_code}: {resp_get_todo.text}"
