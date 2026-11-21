import requests
import uuid
import pytest

BASE_URL = "http://localhost:5000"


def test_register_login_create_and_get_todo():
    # Generate unique email to avoid conflicts
    unique_id = str(uuid.uuid4())
    email = f"test_{unique_id}@example.com"
    password = "TestPassword123!"

    # Step 1: Register a user
    register_payload = {
        "email": email,
        "password": password
    }
    register_response = requests.post(
        f"{BASE_URL}/users/register",
        json=register_payload
    )
    # We don't assert on register status per planned_assertions, but we need it to succeed to proceed
    # However, the requirement says "Register a user and login", implying success is needed for the flow.
    # The planned assertions only cover the final GET /todos/{id}.
    # We will proceed assuming registration succeeded if we can login.

    # Step 2: Login
    login_payload = {
        "email": email,
        "password": password
    }
    login_response = requests.post(
        f"{BASE_URL}/users/login",
        json=login_payload
    )
    
    # Extract token
    assert login_response.status_code == 200, f"Login failed with status {login_response.status_code}: {login_response.text}"
    login_data = login_response.json()
    access_token = login_data.get("accessToken")
    assert access_token is not None, "No access token in login response"

    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }

    # Step 3: Create a todo
    todo_payload = {
        "title": "My Test Todo"
    }
    create_response = requests.post(
        f"{BASE_URL}/todos",
        json=todo_payload,
        headers=headers
    )
    
    # We need the ID from the created todo to proceed
    assert create_response.status_code == 201, f"Create todo failed with status {create_response.status_code}: {create_response.text}"
    created_todo = create_response.json()
    todo_id = created_todo.get("id")
    assert todo_id is not None, "No ID in created todo response"

    # Step 4: Get the todo by ID
    get_response = requests.get(
        f"{BASE_URL}/todos/{todo_id}",
        headers=headers
    )

    # Planned Assertions:
    # 1. The response status code from GET /todos/{id} is 200.
    assert get_response.status_code == 200, f"Expected status 200, got {get_response.status_code}"

    # 2. The 'id' field in the response body from GET /todos/{id} matches the ID of the todo created in the previous step.
    # 3. The 'title' field in the response body from GET /todos/{id} is 'My Test Todo'.
    # 4. The 'isComplete' field in the response body from GET /todos/{id} is false.
    
    response_data = get_response.json()
    assert response_data.get("id") == todo_id, f"Expected id {todo_id}, got {response_data.get('id')}"
    assert response_data.get("title") == "My Test Todo", f"Expected title 'My Test Todo', got {response_data.get('title')}"
    assert response_data.get("isComplete") is False, f"Expected isComplete to be False, got {response_data.get('isComplete')}"
