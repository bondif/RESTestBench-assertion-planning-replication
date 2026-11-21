import uuid

import pytest
import requests


BASE_URL = "http://localhost:5000"


def test_get_todo_by_id_returns_correct_todo():
    # ---------- Register a new user ----------
    email = f"test_{uuid.uuid4().hex}@example.com"
    password = "Password123!"
    register_resp = requests.post(
        f"{BASE_URL}/users/register",
        json={"email": email, "password": password},
    )
    assert register_resp.status_code == 200, f"Register failed: {register_resp.text}"

    # ---------- Login to obtain JWT ----------
    login_resp = requests.post(
        f"{BASE_URL}/users/login",
        json={"email": email, "password": password},
    )
    assert login_resp.status_code == 200, f"Login failed: {login_resp.text}"
    login_json = login_resp.json()
    assert isinstance(login_json, dict)
    assert "accessToken" in login_json
    token = login_json["accessToken"]
    auth_headers = {"Authorization": f"Bearer {token}"}

    # ---------- Create a new todo ----------
    todo_payload = {"title": "Test Todo Item"}
    create_resp = requests.post(
        f"{BASE_URL}/todos",
        json=todo_payload,
        headers=auth_headers,
    )
    assert create_resp.status_code == 201, f"Create todo failed: {create_resp.text}"
    created_todo = create_resp.json()
    assert isinstance(created_todo, dict)

    # Validate created todo structure and values
    assert "id" in created_todo and isinstance(created_todo["id"], int)
    assert created_todo["title"] == todo_payload["title"]
    assert "isComplete" in created_todo
    assert isinstance(created_todo["isComplete"], bool)
    # Default for a new todo should be False
    assert created_todo["isComplete"] is False

    todo_id = created_todo["id"]

    # ---------- Retrieve the todo by ID ----------
    get_resp = requests.get(f"{BASE_URL}/todos/{todo_id}", headers=auth_headers)
    assert get_resp.status_code == 200, f"Get todo failed: {get_resp.text}"
    fetched_todo = get_resp.json()
    assert isinstance(fetched_todo, dict)

    # The fetched todo must match exactly what was created
    assert fetched_todo == created_todo
