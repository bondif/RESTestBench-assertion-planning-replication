import pytest
import requests
import uuid


BASE_URL = "http://localhost:5000"


def test_register_login_create_delete_todo():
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
    assert register_response.status_code == 200, f"Registration failed with status {register_response.status_code}: {register_response.text}"

    # Step 2: Login and get access token
    login_payload = {
        "email": email,
        "password": password
    }
    login_response = requests.post(
        f"{BASE_URL}/users/login",
        json=login_payload
    )
    assert login_response.status_code == 200, f"Login failed with status {login_response.status_code}: {login_response.text}"
    
    login_data = login_response.json()
    assert "accessToken" in login_data, "Login response missing 'accessToken'"
    access_token = login_data["accessToken"]
    assert isinstance(access_token, str) and len(access_token) > 0, "Access token should be a non-empty string"

    # Set up auth headers
    auth_headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }

    # Step 3: Create a todo with title 'Todo to Delete'
    todo_payload = {
        "title": "Todo to Delete",
        "isComplete": False
    }
    create_response = requests.post(
        f"{BASE_URL}/todos",
        json=todo_payload,
        headers=auth_headers
    )
    assert create_response.status_code == 201, f"Todo creation failed with status {create_response.status_code}: {create_response.text}"
    
    todo_data = create_response.json()
    assert "id" in todo_data, "Created todo response missing 'id'"
    todo_id = todo_data["id"]
    assert isinstance(todo_id, int), "Todo ID should be an integer"
    assert todo_data["title"] == "Todo to Delete", f"Todo title mismatch: expected 'Todo to Delete', got '{todo_data['title']}'"

    # Step 4: Delete the todo
    delete_response = requests.delete(
        f"{BASE_URL}/todos/{todo_id}",
        headers=auth_headers
    )
    assert delete_response.status_code == 200, f"Todo deletion failed with status {delete_response.status_code}: {delete_response.text}"

    # Step 5: Verify the todo no longer exists by GET
    get_response = requests.get(
        f"{BASE_URL}/todos/{todo_id}",
        headers=auth_headers
    )
    assert get_response.status_code == 404, f"Expected 404 for deleted todo, got {get_response.status_code}: {get_response.text}"
