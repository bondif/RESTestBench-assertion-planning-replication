import pytest
import requests
import uuid


BASE_URL = "http://localhost:5000"


def test_get_specific_todo_by_id_returns_correct_todo():
    """
    Test that getting a specific todo by ID returns the correct todo.
    
    Steps:
    1. Register a new user
    2. Login to get access token
    3. Create a new todo
    4. Get the todo by its ID
    5. Verify the returned todo matches the created one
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
    assert "accessToken" in login_data, f"Access token not found in login response: {login_data}"
    access_token = login_data["accessToken"]
    
    # Step 3: Create a new todo
    todo_title = f"Test Todo {unique_id}"
    create_payload = {
        "title": todo_title,
        "isComplete": False
    }
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }
    
    create_response = requests.post(
        f"{BASE_URL}/todos",
        json=create_payload,
        headers=headers
    )
    assert create_response.status_code == 201, f"Todo creation failed: {create_response.text}"
    
    created_todo = create_response.json()
    assert "id" in created_todo, f"ID not found in created todo: {created_todo}"
    todo_id = created_todo["id"]
    assert isinstance(todo_id, int), f"Todo ID should be an integer, got: {type(todo_id)}"
    
    # Step 4: Get the todo by its ID
    get_response = requests.get(
        f"{BASE_URL}/todos/{todo_id}",
        headers=headers
    )
    assert get_response.status_code == 200, f"Get todo by ID failed: {get_response.text}"
    
    # Step 5: Verify the returned todo matches the created one
    fetched_todo = get_response.json()
    
    # Check that the ID matches
    assert fetched_todo["id"] == todo_id, f"ID mismatch: expected {todo_id}, got {fetched_todo['id']}"
    
    # Check that the title matches
    assert fetched_todo["title"] == todo_title, f"Title mismatch: expected '{todo_title}', got '{fetched_todo['title']}'"
    
    # Check that isComplete matches
    assert fetched_todo["isComplete"] == False, f"isComplete mismatch: expected False, got {fetched_todo['isComplete']}"
    
    # Verify the response structure has the expected fields
    assert "id" in fetched_todo, "ID field missing in response"
    assert "title" in fetched_todo, "Title field missing in response"
    assert "isComplete" in fetched_todo, "isComplete field missing in response"
    
    # Verify data types
    assert isinstance(fetched_todo["id"], int), f"ID should be integer, got: {type(fetched_todo['id'])}"
    assert isinstance(fetched_todo["title"], str), f"Title should be string, got: {type(fetched_todo['title'])}"
    assert isinstance(fetched_todo["isComplete"], bool), f"isComplete should be boolean, got: {type(fetched_todo['isComplete'])}"
