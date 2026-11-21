import uuid

import pytest
import requests

BASE_URL = "http://localhost:5000"


@pytest.fixture
def user_credentials():
    """Generate a unique user for the test."""
    email = f"test_{uuid.uuid4().hex}@example.com"
    password = "TestPass123!"
    return {"email": email, "password": password}


def test_create_and_get_todo_flow(user_credentials):
    # Register the user
    register_resp = requests.post(
        f"{BASE_URL}/users/register", json=user_credentials
    )
    assert register_resp.status_code == 200  # POST /users/register returns 200 OK

    # Login to obtain an access token
    login_resp = requests.post(f"{BASE_URL}/users/login", json=user_credentials)
    assert login_resp.status_code == 200  # POST /users/login returns 200 OK
    login_data = login_resp.json()
    assert "accessToken" in login_data  # provides an access token
    token = login_data["accessToken"]
    auth_headers = {"Authorization": f"Bearer {token}"}

    # Create a new todo
    todo_payload = {"title": "My Test Todo"}
    create_resp = requests.post(
        f"{BASE_URL}/todos", json=todo_payload, headers=auth_headers
    )
    assert create_resp.status_code == 201  # POST /todos creates a todo and returns 201 Created
    created_todo = create_resp.json()
    assert created_todo.get("title") == "My Test Todo"
    # isComplete defaults to false if not supplied
    assert created_todo.get("isComplete") is False
    assert "id" in created_todo
    todo_id = created_todo["id"]

    # Retrieve the created todo by ID
    get_resp = requests.get(f"{BASE_URL}/todos/{todo_id}", headers=auth_headers)
    assert get_resp.status_code == 200  # GET /todos/{id} with the created ID returns 200 OK
    fetched_todo = get_resp.json()
    assert fetched_todo.get("id") == todo_id  # same ID as the created todo
    assert fetched_todo.get("title") == "My Test Todo"  # title matches
    assert fetched_todo.get("isComplete") is False  # isComplete is false
