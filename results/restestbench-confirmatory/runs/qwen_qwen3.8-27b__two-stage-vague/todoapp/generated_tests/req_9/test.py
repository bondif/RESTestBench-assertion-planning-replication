import pytest
import requests
import uuid


BASE_URL = "http://localhost:5000"


def _register_and_login():
    email = f"test_{uuid.uuid4().hex}@example.com"
    password = "TestPassword123!"

    reg_resp = requests.post(
        f"{BASE_URL}/users/register",
        json={"email": email, "password": password},
    )
    assert reg_resp.status_code == 200, f"Registration failed: {reg_resp.text}"

    login_resp = requests.post(
        f"{BASE_URL}/users/login",
        json={"email": email, "password": password},
    )
    assert login_resp.status_code == 200, f"Login failed: {login_resp.text}"

    token = login_resp.json()["accessToken"]
    return token


def test_update_todo_changes_fields():
    token = _register_and_login()
    headers = {"Authorization": f"Bearer {token}"}

    # Create a todo
    create_payload = {"title": "Original Title", "isComplete": False}
    create_resp = requests.post(f"{BASE_URL}/todos", json=create_payload, headers=headers)
    assert create_resp.status_code == 201, f"Todo creation failed: {create_resp.text}"
    created_todo = create_resp.json()
    todo_id = created_todo["id"]

    # Update the todo: change title and isComplete
    update_payload = {"id": todo_id, "title": "Updated Title", "isComplete": True}
    update_resp = requests.put(f"{BASE_URL}/todos/{todo_id}", json=update_payload, headers=headers)
    assert update_resp.status_code == 200, f"Todo update failed: {update_resp.text}"

    # Verify via GET
    get_resp = requests.get(f"{BASE_URL}/todos/{todo_id}", headers=headers)
    assert get_resp.status_code == 200, f"GET todo failed: {get_resp.text}"
    fetched_todo = get_resp.json()

    # Assert updated title
    assert fetched_todo["title"] == "Updated Title", f"Title not updated: {fetched_todo['title']}"

    # Assert updated isComplete
    assert fetched_todo["isComplete"] is True, f"isComplete not updated: {fetched_todo['isComplete']}"

    # Assert ID remains unchanged
    assert fetched_todo["id"] == todo_id, f"ID changed after update: {fetched_todo['id']} != {todo_id}"
