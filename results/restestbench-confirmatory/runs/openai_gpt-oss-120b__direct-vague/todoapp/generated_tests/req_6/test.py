import uuid

import requests


BASE_URL = "http://localhost:5000"


def test_delete_todo_removes_it():
    # ---------- 1. Register a new user ----------
    email = f"test_user_{uuid.uuid4().hex[:8]}@example.com"
    password = "TestPass123!"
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
    assert isinstance(login_json, dict), "Login response is not JSON object"
    assert "accessToken" in login_json, "accessToken missing in login response"
    token = login_json["accessToken"]
    auth_headers = {"Authorization": f"Bearer {token}"}

    # ---------- 3. Create a new todo ----------
    todo_payload = {"title": "Test Todo Item"}
    create_resp = requests.post(
        f"{BASE_URL}/todos",
        json=todo_payload,
        headers=auth_headers,
        timeout=5,
    )
    assert create_resp.status_code == 201, f"Todo creation failed: {create_resp.text}"
    todo = create_resp.json()
    assert isinstance(todo, dict), "Create response is not a JSON object"
    assert "id" in todo and isinstance(todo["id"], int), "Todo ID missing or not int"
    assert todo.get("title") == todo_payload["title"], "Todo title mismatch"
    assert isinstance(todo.get("isComplete", False), bool), "isComplete not boolean"
    todo_id = todo["id"]

    # ---------- 4. Delete the todo ----------
    delete_resp = requests.delete(
        f"{BASE_URL}/todos/{todo_id}",
        headers=auth_headers,
        timeout=5,
    )
    assert delete_resp.status_code == 200, f"Delete failed: {delete_resp.text}"

    # ---------- 5. Verify the todo is no longer retrievable ----------
    get_resp = requests.get(
        f"{BASE_URL}/todos/{todo_id}",
        headers=auth_headers,
        timeout=5,
    )
    assert get_resp.status_code == 404, f"Deleted todo still accessible: {get_resp.text}"

    # ---------- 6. Verify the todo is absent from the list ----------
    list_resp = requests.get(f"{BASE_URL}/todos", headers=auth_headers, timeout=5)
    assert list_resp.status_code == 200, f"Fetching todo list failed: {list_resp.text}"
    todos_list = list_resp.json()
    assert isinstance(todos_list, list), "Todo list response is not a list"
    ids_in_list = {item["id"] for item in todos_list if isinstance(item, dict) and "id" in item}
    assert todo_id not in ids_in_list, "Deleted todo ID still present in todo list"
