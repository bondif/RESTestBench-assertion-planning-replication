import pytest
import requests
import uuid


BASE_URL = "http://localhost:5000"


def test_register_login_create_and_update_todo():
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
    assert register_response.status_code == 200, f"Registration failed with status {register_response.status_code}: {register_response.text}"

    # Step 2: Login and get access token
    login_payload = {
        "email": email,
        "password": password
    }
    login_response = requests.post(
        f"{BASE_URL}/users/login",
        json=login_payload
    )
    assert login_response.status_code == 200, f"Login failed with status {login_response.status_code}: {login_response.text}"
    
    login_data = login_response.json()
    assert "accessToken" in login_data, "Login response missing 'accessToken'"
    access_token = login_data["accessToken"]
    assert isinstance(access_token, str) and len(access_token) > 0, "Access token should be a non-empty string"

    # Set up auth headers
    auth_headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }

    # Step 3: Create a todo with title 'Original Todo' and isComplete=false
    create_todo_payload = {
        "title": "Original Todo",
        "isComplete": False
    }
    create_response = requests.post(
        f"{BASE_URL}/todos",
        json=create_todo_payload,
        headers=auth_headers
    )
    assert create_response.status_code == 201, f"Todo creation failed with status {create_response.status_code}: {create_response.text}"
    
    created_todo = create_response.json()
    assert "id" in created_todo, "Created todo response missing 'id'"
    todo_id = created_todo["id"]
    assert isinstance(todo_id, int), "Todo ID should be an integer"
    assert created_todo["title"] == "Original Todo", f"Expected title 'Original Todo', got '{created_todo['title']}'"
    assert created_todo["isComplete"] == False, f"Expected isComplete to be False, got {created_todo['isComplete']}"

    # Step 4: Update the todo with PUT /todos/{id} with isComplete=true and title 'Updated Todo'
    update_payload = {
        "id": todo_id,
        "title": "Updated Todo",
        "isComplete": True
    }
    update_response = requests.put(
        f"{BASE_URL}/todos/{todo_id}",
        json=update_payload,
        headers=auth_headers
    )
    assert update_response.status_code == 200, f"Todo update failed with status {update_response.status_code}: {update_response.text}"

    # Step 5: Verify the update by GET /todos/{id}
    get_response = requests.get(
        f"{BASE_URL}/todos/{todo_id}",
        headers=auth_headers
    )
    assert get_response.status_code == 200, f"GET todo failed with status {get_response.status_code}: {get_response.text}"
    
    fetched_todo = get_response.json()
    assert fetched_todo["id"] == todo_id, f"Expected todo ID {todo_id}, got {fetched_todo['id']}"
    assert fetched_todo["title"] == "Updated Todo", f"Expected title 'Updated Todo', got '{fetched_todo['title']}'"
    assert fetched_todo["isComplete"] == True, f"Expected isComplete to be True, got {fetched_todo['isComplete']}"
