import uuid

import pytest
import requests


BASE_URL = "http://localhost:5000"


def _random_email() -> str:
    return f"test_user_{uuid.uuid4().hex}@example.com"


def test_register_login_create_update_todo():
    # ---------- 1. Register ----------
    email = _random_email()
    password = "TestPass123!"
    register_resp = requests.post(
        f"{BASE_URL}/users/register",
        json={"email": email, "password": password},
        headers={"Content-Type": "application/json"},
    )
    assert register_resp.status_code == 200, f"Register failed: {register_resp.text}"

    # ---------- 2. Login ----------
    login_resp = requests.post(
        f"{BASE_URL}/users/login",
        json={"email": email, "password": password},
        headers={"Content-Type": "application/json"},
    )
    assert login_resp.status_code == 200, f"Login failed: {login_resp.text}"
    login_json = login_resp.json()
    assert isinstance(login_json, dict), "Login response is not a JSON object"
    assert "accessToken" in login_json, "accessToken missing in login response"
    assert isinstance(login_json["accessToken"], str), "accessToken is not a string"
    token = login_json["accessToken"]
    auth_headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
    }

    # ---------- 3. Create Todo ----------
    create_resp = requests.post(
        f"{BASE_URL}/todos",
        json={"title": "Original Todo"},
        headers=auth_headers,
    )
    assert create_resp.status_code == 201, f"Create Todo failed: {create_resp.text}"
    todo = create_resp.json()
    assert isinstance(todo, dict), "Create Todo response is not a JSON object"
    assert "id" in todo and isinstance(todo["id"], int), "Todo id missing or not int"
    assert todo.get("title") == "Original Todo", "Todo title mismatch on creation"
    # isComplete defaults to false; API may omit it, so treat missing as False
    is_complete = todo.get("isComplete", False)
    assert isinstance(is_complete, bool), "isComplete is not a boolean"
    assert is_complete is False, "Newly created todo should be incomplete"

    todo_id = todo["id"]

    # ---------- 4. Update Todo ----------
    update_payload = {
        "id": todo_id,
        "title": "Updated Todo",
        "isComplete": True,
    }
    update_resp = requests.put(
        f"{BASE_URL}/todos/{todo_id}",
        json=update_payload,
        headers=auth_headers,
    )
    assert update_resp.status_code == 200, f"Update Todo failed: {update_resp.text}"

    # ---------- 5. Retrieve Updated Todo ----------
    get_resp = requests.get(
        f"{BASE_URL}/todos/{todo_id}",
        headers=auth_headers,
    )
    assert get_resp.status_code == 200, f"Get Todo failed: {get_resp.text}"
    updated_todo = get_resp.json()
    assert isinstance(updated_todo, dict), "Get Todo response is not a JSON object"
    assert updated_todo.get("id") == todo_id, "Todo id mismatch after update"
    assert updated_todo.get("title") == "Updated Todo", "Todo title not updated"
    assert "isComplete" in updated_todo, "isComplete field missing after update"
    assert isinstance(updated_todo["isComplete"], bool), "isComplete is not a boolean"
    assert updated_todo["isComplete"] is True, "Todo should be marked as complete after update"
