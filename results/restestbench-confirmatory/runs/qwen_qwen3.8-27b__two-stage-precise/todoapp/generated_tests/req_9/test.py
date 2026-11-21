import pytest
import requests


def test_register_login_create_update_todo():
    base_url = "http://localhost:5000"

    # Register a user
    register_payload = {
        "email": "testuser@example.com",
        "password": "TestPassword123!"
    }
    register_resp = requests.post(f"{base_url}/users/register", json=register_payload)
    assert register_resp.status_code == 200

    # Login and get access token
    login_payload = {
        "email": "testuser@example.com",
        "password": "TestPassword123!"
    }
    login_resp = requests.post(f"{base_url}/users/login", json=login_payload)
    assert login_resp.status_code == 200
    login_data = login_resp.json()
    assert "accessToken" in login_data
    access_token = login_data["accessToken"]

    headers = {"Authorization": f"Bearer {access_token}"}

    # Create a todo
    create_payload = {
        "title": "Original Todo",
        "isComplete": False
    }
    create_resp = requests.post(f"{base_url}/todos", json=create_payload, headers=headers)
    assert create_resp.status_code == 201
    created_todo = create_resp.json()
    assert "id" in created_todo
    todo_id = created_todo["id"]

    # Update the todo
    update_payload = {
        "id": todo_id,
        "title": "Updated Todo",
        "isComplete": True
    }
    update_resp = requests.put(f"{base_url}/todos/{todo_id}", json=update_payload, headers=headers)
    assert update_resp.status_code == 200

    # Get the updated todo
    get_resp = requests.get(f"{base_url}/todos/{todo_id}", headers=headers)
    assert get_resp.status_code == 200
    updated_todo = get_resp.json()
    assert updated_todo["isComplete"] is True
    assert updated_todo["title"] == "Updated Todo"
