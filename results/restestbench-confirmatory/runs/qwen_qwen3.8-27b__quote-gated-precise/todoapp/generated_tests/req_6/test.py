import pytest
import requests
import uuid

BASE_URL = "http://localhost:5000"


def test_delete_todo_returns_200_then_get_returns_404():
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
    # We don't assert on register status per planned_assertions, but we need it to succeed for login
    # However, the instructions say "You may assert only structural preconditions needed for the test to run"
    # If registration fails, login will fail, and the test won't reach the assertions.
    # But we should not assert on it if it's not in the list? 
    # "Do not make assertions about other behavior... You may assert only structural preconditions needed for the test to run"
    # If registration fails, the test cannot proceed. So asserting it succeeded is a precondition.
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
    access_token = login_data.get("accessToken")
    assert access_token is not None, "Access token not found in login response"

    headers = {
        "Authorization": f"Bearer {access_token}"
    }

    # Step 3: Create a todo
    todo_payload = {
        "title": "Todo to Delete",
        "isComplete": False
    }
    create_response = requests.post(
        f"{BASE_URL}/todos",
        json=todo_payload,
        headers=headers
    )
    assert create_response.status_code == 201, f"Todo creation failed: {create_response.text}"
    
    todo_data = create_response.json()
    todo_id = todo_data.get("id")
    assert todo_id is not None, "Todo ID not found in creation response"

    # Step 4: Delete the todo
    delete_response = requests.delete(
        f"{BASE_URL}/todos/{todo_id}",
        headers=headers
    )
    
    # Assertion 1: DELETE returns 200 OK
    assert delete_response.status_code == 200, f"Expected 200 OK for delete, got {delete_response.status_code}"

    # Step 5: Get the deleted todo
    get_response = requests.get(
        f"{BASE_URL}/todos/{todo_id}",
        headers=headers
    )
    
    # Assertion 2: GET returns 404 Not Found
    assert get_response.status_code == 404, f"Expected 404 Not Found for get, got {get_response.status_code}"
