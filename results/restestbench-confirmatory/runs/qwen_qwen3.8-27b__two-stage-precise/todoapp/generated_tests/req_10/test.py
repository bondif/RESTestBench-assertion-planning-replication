import pytest
import requests
import uuid

BASE_URL = "http://localhost:5000"


def test_register_login_create_todo_and_update_with_mismatched_id():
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
    assert register_response.status_code == 200

    # 2. Login and get access token
    login_payload = {
        "email": email,
        "password": password
    }
    login_response = requests.post(
        f"{BASE_URL}/users/login",
        json=login_payload
    )
    assert login_response.status_code == 200
    login_data = login_response.json()
    assert "accessToken" in login_data
    access_token = login_data["accessToken"]
    assert access_token is not None and len(access_token) > 0

    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }

    # 3. Create a todo
    todo_payload = {
        "title": "Test Todo",
        "isComplete": False
    }
    create_response = requests.post(
        f"{BASE_URL}/todos",
        json=todo_payload,
        headers=headers
    )
    assert create_response.status_code == 201
    todo_data = create_response.json()
    assert "id" in todo_data
    todo_id = todo_data["id"]
    assert isinstance(todo_id, int)

    # 4. Update todo with mismatched ID
    mismatched_id = todo_id + 1
    update_payload = {
        "id": mismatched_id,
        "title": "Updated Todo",
        "isComplete": False
    }
    update_response = requests.put(
        f"{BASE_URL}/todos/{todo_id}",
        json=update_payload,
        headers=headers
    )
    assert update_response.status_code == 400
