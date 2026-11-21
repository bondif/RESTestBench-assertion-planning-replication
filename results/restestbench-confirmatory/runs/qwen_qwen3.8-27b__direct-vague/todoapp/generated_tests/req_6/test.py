import pytest
import requests
import uuid

BASE_URL = "http://localhost:5000"


def test_deleting_a_todo_removes_it_from_the_database():
    """
    Test that deleting a todo removes it from the database.
    
    Steps:
    1. Register a new user
    2. Login to get access token
    3. Create a new todo
    4. Verify the todo exists (GET by ID)
    5. Delete the todo
    6. Verify the todo is no longer accessible (GET by ID should return 404)
    7. Verify the todo is not in the list of all todos
    """
    # Generate unique email to avoid conflicts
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
    assert "accessToken" in login_data, f"Login response missing accessToken: {login_data}"
    access_token = login_data["accessToken"]
    
    # Set up auth headers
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
    create_response = requests.post(
        f"{BASE_URL}/todos",
        json=create_payload,
        headers=headers
    )
    assert create_response.status_code == 201, f"Todo creation failed: {create_response.text}"
    
    created_todo = create_response.json()
    assert "id" in created_todo, f"Created todo missing id: {created_todo}"
    todo_id = created_todo["id"]
    assert created_todo["title"] == todo_title, f"Todo title mismatch: {created_todo['title']} != {todo_title}"
    assert created_todo["isComplete"] == False, f"Todo isComplete should be False: {created_todo['isComplete']}"
    
    # Step 4: Verify the todo exists (GET by ID)
    get_response = requests.get(
        f"{BASE_URL}/todos/{todo_id}",
        headers=headers
    )
    assert get_response.status_code == 200, f"Todo not found after creation: {get_response.text}"
    fetched_todo = get_response.json()
    assert fetched_todo["id"] == todo_id, f"Todo ID mismatch: {fetched_todo['id']} != {todo_id}"
    assert fetched_todo["title"] == todo_title, f"Todo title mismatch: {fetched_todo['title']} != {todo_title}"
    
    # Step 5: Delete the todo
    delete_response = requests.delete(
        f"{BASE_URL}/todos/{todo_id}",
        headers=headers
    )
    assert delete_response.status_code == 200, f"Todo deletion failed: {delete_response.text}"
    
    # Step 6: Verify the todo is no longer accessible (GET by ID should return 404)
    get_after_delete_response = requests.get(
        f"{BASE_URL}/todos/{todo_id}",
        headers=headers
    )
    assert get_after_delete_response.status_code == 404, \
        f"Todo should not be found after deletion, but got status {get_after_delete_response.status_code}: {get_after_delete_response.text}"
    
    # Step 7: Verify the todo is not in the list of all todos
    list_response = requests.get(
        f"{BASE_URL}/todos",
        headers=headers
    )
    assert list_response.status_code == 200, f"Failed to get todos list: {list_response.text}"
    
    todos_list = list_response.json()
    assert isinstance(todos_list, list), f"Todos list should be a list: {type(todos_list)}"
    
    # Check that the deleted todo is not in the list
    for todo in todos_list:
        assert todo["id"] != todo_id, f"Deleted todo with id {todo_id} still present in todos list"
