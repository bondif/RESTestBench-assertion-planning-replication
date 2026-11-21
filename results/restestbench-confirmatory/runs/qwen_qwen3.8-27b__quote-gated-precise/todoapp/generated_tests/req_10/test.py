import pytest
import requests
import uuid

BASE_URL = "http://localhost:5000"


def test_put_todo_with_mismatched_id_returns_400():
    # Generate unique email to avoid conflicts
    unique_id = str(uuid.uuid4())
    email = f"test_{unique_id}@example.com"
    password = "TestPassword123!"

    # Step 1: Register a user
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

    # Step 3: Create a todo
    create_payload = {
        "title": "Test Todo",
        "isComplete": False
    }
    create_resp = requests.post(f"{BASE_URL}/todos", json=create_payload, headers=headers)
    assert create_resp.status_code == 201, f"Todo creation failed: {create_resp.text}"
    
    todo_data = create_resp.json()
    todo_id = todo_data.get("id")
    assert todo_id is not None, "Todo ID not found in creation response"

    # Step 4: Call PUT /todos/{id} with a mismatched ID in the body
    mismatched_id = todo_id + 1  # Ensure it's different from the actual todo ID
    update_payload = {
        "id": mismatched_id,
        "title": "Updated Todo",
        "isComplete": False
    }
    
    put_resp = requests.put(
        f"{BASE_URL}/todos/{todo_id}",
        json=update_payload,
        headers=headers
    )

    # Planned assertion: Verify the response status is 400 Bad Request
    assert put_resp.status_code == 400, f"Expected 400 Bad Request, but got {put_resp.status_code}: {put_resp.text}"
