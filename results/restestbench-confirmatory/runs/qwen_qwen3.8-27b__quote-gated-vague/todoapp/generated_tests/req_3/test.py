import pytest
import requests


BASE_URL = "http://localhost:5000"


def test_get_specific_todo_by_id_returns_correct_todo():
    # Register a new user
    email = "test_user@example.com"
    password = "TestPassword123!"
    register_payload = {"email": email, "password": password}
    register_resp = requests.post(f"{BASE_URL}/users/register", json=register_payload)
    assert register_resp.status_code == 200, f"Registration failed: {register_resp.text}"

    # Login to get access token
    login_payload = {"email": email, "password": password}
    login_resp = requests.post(f"{BASE_URL}/users/login", json=login_payload)
    assert login_resp.status_code == 200, f"Login failed: {login_resp.text}"
    token_data = login_resp.json()
    access_token = token_data["accessToken"]
    headers = {"Authorization": f"Bearer {access_token}"}

    # Create a new todo
    todo_payload = {"title": "Test Todo Item", "isComplete": False}
    create_resp = requests.post(f"{BASE_URL}/todos", json=todo_payload, headers=headers)
    assert create_resp.status_code == 201, f"Todo creation failed: {create_resp.text}"
    created_todo = create_resp.json()
    todo_id = created_todo["id"]
    expected_title = created_todo["title"]
    expected_is_complete = created_todo.get("isComplete", False)

    # Get the specific todo by ID
    get_resp = requests.get(f"{BASE_URL}/todos/{todo_id}", headers=headers)
    assert get_resp.status_code == 200, f"Get todo by ID failed: {get_resp.text}"
    retrieved_todo = get_resp.json()

    # Assert that the retrieved todo matches the created todo
    assert retrieved_todo["id"] == todo_id, f"ID mismatch: expected {todo_id}, got {retrieved_todo['id']}"
    assert retrieved_todo["title"] == expected_title, f"Title mismatch: expected {expected_title}, got {retrieved_todo['title']}"
    assert retrieved_todo.get("isComplete", False) == expected_is_complete, (
        f"isComplete mismatch: expected {expected_is_complete}, got {retrieved_todo.get('isComplete', False)}"
    )
