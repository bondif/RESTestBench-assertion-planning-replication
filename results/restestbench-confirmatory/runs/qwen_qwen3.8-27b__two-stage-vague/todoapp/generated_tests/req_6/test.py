import pytest
import requests
import uuid


BASE_URL = "http://localhost:5000"


def test_deleting_todo_removes_it_from_database():
    # Generate unique email to avoid conflicts
    unique_id = uuid.uuid4().hex
    email = f"test_{unique_id}@example.com"
    password = "TestPassword123!"

    # Step 1: Register a new user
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

    # Step 3: Create a new todo
    todo_title = f"Test Todo {unique_id}"
    create_payload = {
        "title": todo_title,
        "isComplete": False
    }
    create_resp = requests.post(f"{BASE_URL}/todos", json=create_payload, headers=headers)
    assert create_resp.status_code == 201, f"Todo creation failed: {create_resp.text}"
    
    created_todo = create_resp.json()
    todo_id = created_todo.get("id")
    assert todo_id is not None, "Todo ID not found in creation response"

    # Step 4: Delete the todo
    delete_resp = requests.delete(f"{BASE_URL}/todos/{todo_id}", headers=headers)
    assert delete_resp.status_code == 200, f"Todo deletion failed: {delete_resp.text}"

    # Assertion 1: After deleting a todo, a GET request for that todo by ID returns a 404 status code.
    get_by_id_resp = requests.get(f"{BASE_URL}/todos/{todo_id}", headers=headers)
    assert get_by_id_resp.status_code == 404, f"Expected 404 after deletion, got {get_by_id_resp.status_code}"

    # Assertion 2: After deleting a todo, a GET request for all todos does not include the deleted todo.
    get_all_resp = requests.get(f"{BASE_URL}/todos", headers=headers)
    assert get_all_resp.status_code == 200, f"Failed to get all todos: {get_all_resp.text}"
    
    all_todos = get_all_resp.json()
    assert isinstance(all_todos, list), "Expected a list of todos"
    
    deleted_todo_ids = [t.get("id") for t in all_todos]
    assert todo_id not in deleted_todo_ids, f"Deleted todo with ID {todo_id} still present in list of todos"
