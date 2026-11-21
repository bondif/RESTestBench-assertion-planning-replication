import pytest
import requests
import uuid


BASE_URL = "http://localhost:5000"


def test_put_todo_with_mismatched_id_returns_400():
    """
    Test scenario:
    1. Register a user
    2. Login to get access token
    3. Create a todo (returns ID=X)
    4. Call PUT /todos/X with a request body where id=Y (different from X)
    5. Verify the response status is 400 Bad Request
    """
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
    assert register_response.status_code == 200, (
        f"Registration failed with status {register_response.status_code}: {register_response.text}"
    )

    # Step 2: Login to get access token
    login_payload = {
        "email": email,
        "password": password
    }
    login_response = requests.post(
        f"{BASE_URL}/users/login",
        json=login_payload
    )
    assert login_response.status_code == 200, (
        f"Login failed with status {login_response.status_code}: {login_response.text}"
    )

    login_data = login_response.json()
    assert "accessToken" in login_data, "Login response missing 'accessToken'"
    access_token = login_data["accessToken"]
    assert isinstance(access_token, str) and len(access_token) > 0, "Access token is empty or not a string"

    # Step 3: Create a todo
    todo_payload = {
        "title": "Test Todo for ID Mismatch",
        "isComplete": False
    }
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }
    create_response = requests.post(
        f"{BASE_URL}/todos",
        json=todo_payload,
        headers=headers
    )
    assert create_response.status_code == 201, (
        f"Todo creation failed with status {create_response.status_code}: {create_response.text}"
    )

    created_todo = create_response.json()
    assert "id" in created_todo, "Created todo response missing 'id'"
    todo_id = created_todo["id"]
    assert isinstance(todo_id, int), f"Todo ID is not an integer: {type(todo_id)}"

    # Step 4: Call PUT /todos/X with a request body where id=Y (different from X)
    mismatched_id = todo_id + 1  # Y is different from X
    update_payload = {
        "id": mismatched_id,
        "title": "Updated Title",
        "isComplete": False
    }
    put_response = requests.put(
        f"{BASE_URL}/todos/{todo_id}",
        json=update_payload,
        headers=headers
    )

    # Step 5: Verify the response status is 400 Bad Request
    assert put_response.status_code == 400, (
        f"Expected 400 Bad Request for ID mismatch, but got {put_response.status_code}: {put_response.text}"
    )
