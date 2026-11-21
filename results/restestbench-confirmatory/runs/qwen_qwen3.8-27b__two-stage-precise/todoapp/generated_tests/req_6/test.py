import pytest
import requests
import uuid

BASE_URL = "http://localhost:5000"


def test_register_login_create_delete_todo():
    # Generate unique email to avoid conflicts
    unique_id = str(uuid.uuid4())
    email = f"test_{unique_id}@example.com"
    password = "TestPassword123!"

    # 1. Register a user
    register_payload = {
        "email": email,
        "password": password
    }
    register_response = requests.post(
        f"{BASE_URL}/users/register",
        json=register_payload
    )
    assert register_response.status_code == 200, f"Expected 200 OK for register, got {register_response.status_code}"

    # 2. Login and get access token
    login_payload = {
        "email": email,
        "password": password
    }
    login_response = requests.post(
        f"{BASE_URL}/users/login",
        json=login_payload
    )
    assert login_response.status_code == 200, f"Expected 200 OK for login, got {login_response.status_code}"
    
    login_data = login_response.json()
    assert "accessToken" in login_data, "Login response does not include an access token"
    access_token = login_data["accessToken"]
    
    headers = {
        "Authorization": f"Bearer {access_token}"
    }

    # 3. Create a todo with title 'Todo to Delete'
    todo_payload = {
        "title": "Todo to Delete",
        "isComplete": False
    }
    create_response = requests.post(
        f"{BASE_URL}/todos",
        json=todo_payload,
        headers=headers
    )
    assert create_response.status_code == 201, f"Expected 201 Created for todo creation, got {create_response.status_code}"
    
    todo_data = create_response.json()
    assert "id" in todo_data, "Created todo response does not include a todo ID"
    todo_id = todo_data["id"]

    # 4. Delete the todo
    delete_response = requests.delete(
        f"{BASE_URL}/todos/{todo_id}",
        headers=headers
    )
    assert delete_response.status_code == 200, f"Expected 200 OK for delete, got {delete_response.status_code}"

    # 5. Verify the todo is no longer found
    get_response = requests.get(
        f"{BASE_URL}/todos/{todo_id}",
        headers=headers
    )
    assert get_response.status_code == 404, f"Expected 404 Not Found after deletion, got {get_response.status_code}"
