import pytest
import requests
import uuid


BASE_URL = "http://localhost:5000"


def test_updating_a_todo_correctly_changes_its_fields():
    """
    Test that updating a todo correctly changes its fields.
    
    Steps:
    1. Register a new user
    2. Login to get access token
    3. Create a new todo
    4. Update the todo with new title and isComplete
    5. Verify the update was successful
    6. Get the todo by ID and verify the fields were changed
    """
    # Generate unique email for this test
    unique_id = str(uuid.uuid4())
    email = f"test_{unique_id}@example.com"
    password = "TestPassword123!"
    
    # Step 1: Register a new user
    register_payload = {
        "email": email,
        "password": password
    }
    register_response = requests.post(
        f"{BASE_URL}/users/register",
        json=register_payload
    )
    assert register_response.status_code == 200, f"Registration failed: {register_response.text}"
    
    # Step 2: Login to get access token
    login_payload = {
        "email": email,
        "password": password
    }
    login_response = requests.post(
        f"{BASE_URL}/users/login",
        json=login_payload
    )
    assert login_response.status_code == 200, f"Login failed: {login_response.text}"
    
    login_data = login_response.json()
    assert "accessToken" in login_data, f"Missing accessToken in login response: {login_data}"
    access_token = login_data["accessToken"]
    
    # Set up auth headers
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }
    
    # Step 3: Create a new todo
    original_title = "Original Todo Title"
    create_payload = {
        "title": original_title,
        "isComplete": False
    }
    create_response = requests.post(
        f"{BASE_URL}/todos",
        json=create_payload,
        headers=headers
    )
    assert create_response.status_code == 201, f"Todo creation failed: {create_response.text}"
    
    created_todo = create_response.json()
    assert "id" in created_todo, f"Missing id in created todo: {created_todo}"
    todo_id = created_todo["id"]
    assert created_todo["title"] == original_title, f"Title mismatch after creation: {created_todo}"
    assert created_todo["isComplete"] == False, f"isComplete should be False after creation: {created_todo}"
    
    # Step 4: Update the todo with new values
    updated_title = "Updated Todo Title"
    update_payload = {
        "id": todo_id,
        "title": updated_title,
        "isComplete": True
    }
    update_response = requests.put(
        f"{BASE_URL}/todos/{todo_id}",
        json=update_payload,
        headers=headers
    )
    assert update_response.status_code == 200, f"Todo update failed: {update_response.text}"
    
    # Step 5: Get the todo by ID and verify the fields were changed
    get_response = requests.get(
        f"{BASE_URL}/todos/{todo_id}",
        headers=headers
    )
    assert get_response.status_code == 200, f"Failed to get updated todo: {get_response.text}"
    
    updated_todo = get_response.json()
    assert updated_todo["id"] == todo_id, f"ID mismatch: expected {todo_id}, got {updated_todo['id']}"
    assert updated_todo["title"] == updated_title, f"Title not updated: expected '{updated_title}', got '{updated_todo['title']}'"
    assert updated_todo["isComplete"] == True, f"isComplete not updated: expected True, got {updated_todo['isComplete']}"
    
    # Cleanup: Delete the todo
    delete_response = requests.delete(
        f"{BASE_URL}/todos/{todo_id}",
        headers=headers
    )
    assert delete_response.status_code == 200, f"Todo deletion failed: {delete_response.text}"
