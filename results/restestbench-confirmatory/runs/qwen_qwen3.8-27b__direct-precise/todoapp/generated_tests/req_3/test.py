import pytest
import requests
import uuid


def test_register_login_create_and_get_todo():
    base_url = "http://localhost:5000"
    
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
        f"{base_url}/users/register",
        json=register_payload
    )
    
    assert register_response.status_code == 200, f"Registration failed with status {register_response.status_code}: {register_response.text}"
    
    # Step 2: Login and get access token
    login_payload = {
        "email": email,
        "password": password
    }
    
    login_response = requests.post(
        f"{base_url}/users/login",
        json=login_payload
    )
    
    assert login_response.status_code == 200, f"Login failed with status {login_response.status_code}: {login_response.text}"
    
    login_data = login_response.json()
    assert "accessToken" in login_data, "Login response missing 'accessToken'"
    access_token = login_data["accessToken"]
    assert access_token, "Access token is empty"
    
    # Step 3: Create a todo with title 'My Test Todo'
    todo_payload = {
        "title": "My Test Todo",
        "isComplete": False
    }
    
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }
    
    create_response = requests.post(
        f"{base_url}/todos",
        json=todo_payload,
        headers=headers
    )
    
    assert create_response.status_code == 201, f"Todo creation failed with status {create_response.status_code}: {create_response.text}"
    
    created_todo = create_response.json()
    assert "id" in created_todo, "Created todo response missing 'id'"
    todo_id = created_todo["id"]
    assert isinstance(todo_id, int), f"Todo ID should be an integer, got {type(todo_id)}"
    assert created_todo["title"] == "My Test Todo", f"Created todo title mismatch: expected 'My Test Todo', got '{created_todo['title']}'"
    
    # Step 4: Get the todo by ID
    get_response = requests.get(
        f"{base_url}/todos/{todo_id}",
        headers=headers
    )
    
    assert get_response.status_code == 200, f"GET todo failed with status {get_response.status_code}: {get_response.text}"
    
    fetched_todo = get_response.json()
    
    # Verify the returned todo has the same ID
    assert "id" in fetched_todo, "Fetched todo response missing 'id'"
    assert fetched_todo["id"] == todo_id, f"Todo ID mismatch: expected {todo_id}, got {fetched_todo['id']}"
    
    # Verify the title is 'My Test Todo'
    assert "title" in fetched_todo, "Fetched todo response missing 'title'"
    assert fetched_todo["title"] == "My Test Todo", f"Todo title mismatch: expected 'My Test Todo', got '{fetched_todo['title']}'"
    
    # Verify isComplete is false
    assert "isComplete" in fetched_todo, "Fetched todo response missing 'isComplete'"
    assert fetched_todo["isComplete"] is False, f"Todo isComplete should be False, got {fetched_todo['isComplete']}"
