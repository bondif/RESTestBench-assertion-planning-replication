import uuid

import pytest
import requests


BASE_URL = "http://localhost:5000"


def test_create_and_get_todo():
    # ---------- 1. Register a new user ----------
    email = f"testuser_{uuid.uuid4().hex}@example.com"
    password = "TestPassword123!"
    register_resp = requests.post(
        f"{BASE_URL}/users/register",
        json={"email": email, "password": password},
    )
    assert register_resp.status_code == 200, f"Register failed: {register_resp.text}"

    # ---------- 2. Login to obtain JWT ----------
    login_resp = requests.post(
        f"{BASE_URL}/users/login",
        json={"email": email, "password": password},
    )
    assert login_resp.status_code == 200, f"Login failed: {login_resp.text}"
    login_json = login_resp.json()
    assert isinstance(login_json, dict), "Login response is not JSON object"
    assert "accessToken" in login_json, "accessToken missing in login response"
    access_token = login_json["accessToken"]
    assert isinstance(access_token, str) and access_token, "accessToken is not a non‑empty string"

    auth_headers = {"Authorization": f"Bearer {access_token}"}

    # ---------- 3. Create a new todo ----------
    todo_title = "My Test Todo"
    create_resp = requests.post(
        f"{BASE_URL}/todos",
        headers=auth_headers,
        json={"title": todo_title},
    )
    assert create_resp.status_code == 201, f"Todo creation failed: {create_resp.text}"
    todo_created = create_resp.json()
    assert isinstance(todo_created, dict), "Create response is not JSON object"
    # Verify required fields and types
    assert "id" in todo_created, "Created todo missing 'id'"
    assert isinstance(todo_created["id"], int), "'id' is not an integer"
    assert "title" in todo_created, "Created todo missing 'title'"
    assert isinstance(todo_created["title"], str), "'title' is not a string"
    assert todo_created["title"] == todo_title, "Created todo title mismatch"
    # isComplete may be omitted (default false) or present; treat both cases
    is_complete = todo_created.get("isComplete", False)
    assert isinstance(is_complete, bool), "'isComplete' is not a boolean"
    assert is_complete is False, "New todo should be incomplete by default"

    todo_id = todo_created["id"]

    # ---------- 4. Retrieve the todo by ID ----------
    get_resp = requests.get(f"{BASE_URL}/todos/{todo_id}", headers=auth_headers)
    assert get_resp.status_code == 200, f"Get todo failed: {get_resp.text}"
    todo_fetched = get_resp.json()
    assert isinstance(todo_fetched, dict), "Get response is not JSON object"

    # Verify fields and values
    assert "id" in todo_fetched, "Fetched todo missing 'id'"
    assert todo_fetched["id"] == todo_id, "Fetched todo ID does not match created ID"
    assert isinstance(todo_fetched["id"], int), "'id' is not an integer"

    assert "title" in todo_fetched, "Fetched todo missing 'title'"
    assert todo_fetched["title"] == todo_title, "Fetched todo title mismatch"
    assert isinstance(todo_fetched["title"], str), "'title' is not a string"

    assert "isComplete" in todo_fetched, "Fetched todo missing 'isComplete'"
    assert isinstance(todo_fetched["isComplete"], bool), "'isComplete' is not a boolean"
    assert todo_fetched["isComplete"] is False, "Fetched todo should be incomplete"
