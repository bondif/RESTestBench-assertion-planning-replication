import uuid

import pytest
import requests


BASE_URL = "http://localhost:5000"


def test_register_login_create_delete_todo():
    # ---------- 1. Register a new user ----------
    email = f"testuser_{uuid.uuid4().hex[:8]}@example.com"
    password = "TestPassword123!"

    register_resp = requests.post(
        f"{BASE_URL}/users/register",
        json={"email": email, "password": password},
        timeout=5,
    )
    assert register_resp.status_code == 200, f"Register failed: {register_resp.text}"

    # ---------- 2. Login to obtain JWT ----------
    login_resp = requests.post(
        f"{BASE_URL}/users/login",
        json={"email": email, "password": password},
        timeout=5,
    )
    assert login_resp.status_code == 200, f"Login failed: {login_resp.text}"
    login_json = login_resp.json()
    assert isinstance(login_json, dict), "Login response is not JSON"
    assert "accessToken" in login_json, "accessToken missing in login response"
    token = login_json["accessToken"]
    auth_headers = {"Authorization": f"Bearer {token}"}

    # ---------- 3. Create a todo ----------
    todo_title = "Todo to Delete"
    create_resp = requests.post(
        f"{BASE_URL}/todos",
        json={"title": todo_title},
        headers=auth_headers,
        timeout=5,
    )
    assert create_resp.status_code == 201, f"Create todo failed: {create_resp.text}"
    todo = create_resp.json()
    assert isinstance(todo, dict), "Create response is not JSON"
    assert "id" in todo and isinstance(todo["id"], int), "Todo ID missing or not integer"
    assert todo.get("title") == todo_title, "Todo title does not match"
    todo_id = todo["id"]

    # ---------- 4. Delete the todo ----------
    delete_resp = requests.delete(
        f"{BASE_URL}/todos/{todo_id}",
        headers=auth_headers,
        timeout=5,
    )
    assert delete_resp.status_code == 200, f"Delete failed: {delete_resp.text}"

    # ---------- 5. Verify the todo no longer exists ----------
    get_resp = requests.get(
        f"{BASE_URL}/todos/{todo_id}",
        headers=auth_headers,
        timeout=5,
    )
    assert get_resp.status_code == 404, f"Expected 404 after delete, got {get_resp.status_code}"
