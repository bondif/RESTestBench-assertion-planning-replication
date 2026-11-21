import pytest
import requests
import uuid


BASE_URL = "http://localhost:5000"


def test_delete_todo_removes_it_from_database():
    # Generate unique email to avoid conflicts
    unique_id = uuid.uuid4().hex
    email = f"test_{unique_id}@example.com"
    password = "TestPassword123!"

    # Step 1: Register a new user
    register_payload = {
        "email": email,
        "password": password
    }
    register_resp = requests.post(f"{BASE_URL}/users/register", json=register_payload)
    assert register_resp.status_code == 200, f"Registration failed: {register_resp.text}"

    # Step 2: Login to get access token
    login_payload = {
        "email": email,
        "password": password
    }
    login_resp = requests.post(f"{BASE_URL}/users/login", json=login_payload)
    assert login_resp.status_code == 200, f"Login failed: {login_resp.text}"
    
    login_data = login_resp.json()
    access_token = login_data.get("accessToken")
    assert access_token is not None, "Access token not found in login response"

    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }

    # Step 3: Create a new todo
    todo_payload = {
        "title": f"Test Todo {unique_id}",
        "isComplete": False
    }
    create_resp = requests.post(f"{BASE_URL}/todos", json=todo_payload, headers=headers)
    assert create_resp.status_code == 201, f"Todo creation failed: {create_resp.text}"
    
    created_todo = create_resp.json()
    todo_id = created_todo.get("id")
    assert todo_id is not None, "Todo ID not found in creation response"

    # Step 4: Verify the todo exists before deletion
    get_before_resp = requests.get(f"{BASE_URL}/todos/{todo_id}", headers=headers)
    assert get_before_resp.status_code == 200, f"Todo not found before deletion: {get_before_resp.text}"

    # Step 5: Delete the todo
    delete_resp = requests.delete(f"{BASE_URL}/todos/{todo_id}", headers=headers)
    assert delete_resp.status_code == 200, f"Todo deletion failed: {delete_resp.text}"

    # Step 6: Verify the todo is removed from the database
    # According to the requirement, deleting a todo removes it from the database.
    # We verify this by attempting to retrieve it again, which should result in a 404.
    get_after_resp = requests.get(f"{BASE_URL}/todos/{todo_id}", headers=headers)
    assert get_after_resp.status_code == 404, f"Todo still exists after deletion: {get_after_resp.text}"
