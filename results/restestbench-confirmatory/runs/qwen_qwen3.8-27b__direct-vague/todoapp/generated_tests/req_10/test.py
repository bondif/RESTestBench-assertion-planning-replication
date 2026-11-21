import pytest
import requests
import uuid


BASE_URL = "http://localhost:5000"


def test_update_todo_with_mismatched_id_returns_bad_request():
    """
    Test that updating a todo with a mismatched ID (path ID != body ID) returns 400 Bad Request.
    
    Steps:
    1. Register a new user
    2. Login to get access token
    3. Create a todo (get its actual ID)
    4. Attempt to update the todo using a DIFFERENT ID in the path than in the body
    5. Assert that the response is 400 Bad Request
    """
    # Generate unique email for this test
    unique_email = f"test_{uuid.uuid4().hex[:8]}@example.com"
    password = "TestPassword123!"
    
    # Step 1: Register a new user
    register_payload = {
        "email": unique_email,
        "password": password
    }
    register_response = requests.post(
        f"{BASE_URL}/users/register",
        json=register_payload,
        headers={"Content-Type": "application/json"}
    )
    assert register_response.status_code == 200, f"Registration failed: {register_response.text}"
    
    # Step 2: Login to get access token
    login_payload = {
        "email": unique_email,
        "password": password
    }
    login_response = requests.post(
        f"{BASE_URL}/users/login",
        json=login_payload,
        headers={"Content-Type": "application/json"}
    )
    assert login_response.status_code == 200, f"Login failed: {login_response.text}"
    
    login_data = login_response.json()
    assert "accessToken" in login_data, f"Login response missing accessToken: {login_data}"
    access_token = login_data["accessToken"]
    
    auth_headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }
    
    # Step 3: Create a todo
    create_payload = {
        "title": "Test Todo for Mismatch",
        "isComplete": False
    }
    create_response = requests.post(
        f"{BASE_URL}/todos",
        json=create_payload,
        headers=auth_headers
    )
    assert create_response.status_code == 201, f"Todo creation failed: {create_response.text}"
    
    created_todo = create_response.json()
    assert "id" in created_todo, f"Created todo missing id: {created_todo}"
    actual_todo_id = created_todo["id"]
    
    # Step 4: Attempt to update with mismatched ID
    # Use a different ID in the path than in the body
    mismatched_path_id = actual_todo_id + 99999  # A clearly different ID
    update_payload = {
        "id": actual_todo_id,  # Body has the correct ID
        "title": "Updated Title",
        "isComplete": True
    }
    
    update_response = requests.put(
        f"{BASE_URL}/todos/{mismatched_path_id}",
        json=update_payload,
        headers=auth_headers
    )
    
    # Step 5: Assert that the response is 400 Bad Request
    assert update_response.status_code == 400, (
        f"Expected 400 Bad Request for mismatched ID, but got {update_response.status_code}. "
        f"Response: {update_response.text}"
    )
