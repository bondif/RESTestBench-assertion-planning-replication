import pytest
import requests
import uuid


BASE_URL = "http://localhost:5000"


def test_update_todo_changes_fields():
    # Generate unique email to avoid conflicts
    unique_id = uuid.uuid4().hex
    email = f"test_{unique_id}@example.com"
    password = "TestPassword123!"

    # Register a new user
    register_payload = {
        "email": email,
        "password": password
    }
    register_resp = requests.post(f"{BASE_URL}/users/register", json=register_payload)
    assert register_resp.status_code == 200, f"Registration failed: {register_resp.text}"

    # Login to get access token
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

    # Create a new todo
    create_payload = {
        "title": "Original Title",
        "isComplete": False
    }
    create_resp = requests.post(f"{BASE_URL}/todos", json=create_payload, headers=headers)
    assert create_resp.status_code == 201, f"Todo creation failed: {create_resp.text}"
    
    created_todo = create_resp.json()
    todo_id = created_todo.get("id")
    assert todo_id is not None, "Todo ID not found in creation response"

    # Update the todo with new title and isComplete
    update_payload = {
        "id": todo_id,
        "title": "Updated Title",
        "isComplete": True
    }
    update_resp = requests.put(f"{BASE_URL}/todos/{todo_id}", json=update_payload, headers=headers)
    assert update_resp.status_code == 200, f"Todo update failed: {update_resp.text}"

    # Retrieve the updated todo to verify changes
    get_resp = requests.get(f"{BASE_URL}/todos/{todo_id}", headers=headers)
    assert get_resp.status_code == 200, f"Failed to retrieve updated todo: {get_resp.text}"
    
    updated_todo = get_resp.json()
    
    # Assert that the title field has changed to the new value
    assert updated_todo.get("title") == "Updated Title", f"Title was not updated correctly. Expected 'Updated Title', got '{updated_todo.get('title')}'"
    
    # Assert that the isComplete field has changed to the new value
    assert updated_todo.get("isComplete") is True, f"isComplete was not updated correctly. Expected True, got {updated_todo.get('isComplete')}"
