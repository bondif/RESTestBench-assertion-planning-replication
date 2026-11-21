import pytest
import requests
import uuid

BASE_URL = "http://localhost:5000"


def test_register_login_create_update_todo():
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
    # We don't assert on register response status per planned_assertions, 
    # but we need to proceed. If registration fails, login will likely fail too.
    # However, the requirement says "Register a user and login", implying success.
    # The planned assertions only cover the todo behavior.
    # We'll assume registration succeeds for the test to proceed meaningfully.

    # Step 2: Login
    login_payload = {
        "email": email,
        "password": password
    }
    login_response = requests.post(
        f"{BASE_URL}/users/login",
        json=login_payload
    )
    assert login_response.status_code == 200, f"Login failed with status {login_response.status_code}"
    login_data = login_response.json()
    access_token = login_data.get("accessToken")
    assert access_token is not None, "No access token in login response"

    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }

    # Step 3: Create a todo
    create_payload = {
        "title": "Original Todo",
        "isComplete": False
    }
    create_response = requests.post(
        f"{BASE_URL}/todos",
        json=create_payload,
        headers=headers
    )
    assert create_response.status_code == 201, f"Create todo failed with status {create_response.status_code}"
    created_todo = create_response.json()
    todo_id = created_todo.get("id")
    assert todo_id is not None, "No ID in created todo response"

    # Assertion 1: The created todo should have isComplete set to false.
    assert created_todo.get("isComplete") is False, f"Expected isComplete to be False, got {created_todo.get('isComplete')}"

    # Step 4: Update the todo
    update_payload = {
        "id": todo_id,
        "title": "Updated Todo",
        "isComplete": True
    }
    update_response = requests.put(
        f"{BASE_URL}/todos/{todo_id}",
        json=update_payload,
        headers=headers
    )

    # Assertion 2: The PUT /todos/{id} request should return a 200 OK status.
    assert update_response.status_code == 200, f"Update todo failed with status {update_response.status_code}"

    # Step 5: Get the updated todo
    get_response = requests.get(
        f"{BASE_URL}/todos/{todo_id}",
        headers=headers
    )
    assert get_response.status_code == 200, f"Get todo failed with status {get_response.status_code}"
    updated_todo = get_response.json()

    # Assertion 3: After the update, the todo's isComplete field should be true.
    assert updated_todo.get("isComplete") is True, f"Expected isComplete to be True, got {updated_todo.get('isComplete')}"

    # Assertion 4: After the update, the todo's title should be 'Updated Todo'.
    assert updated_todo.get("title") == "Updated Todo", f"Expected title to be 'Updated Todo', got {updated_todo.get('title')}"
