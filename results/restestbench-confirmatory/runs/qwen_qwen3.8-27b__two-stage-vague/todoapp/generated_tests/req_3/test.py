```python
import pytest
import requests
import uuid

BASE_URL = "http://localhost:5000"


def _register_and_login():
    email = f"test_{uuid.uuid4().hex}@example.com"
    password = "TestPassword123!"
    
    # Register
    reg_resp = requests.post(
        f"{BASE_URL}/users/register",
        json={"email": email, "password": password}
    )
    assert reg_resp.status_code == 200, f"Registration failed: {reg_resp.text}"
    
    # Login
    login_resp = requests.post(
        f"{BASE_URL}/users/login",
        json={"email": email, "password": password}
    )
    assert login_resp.status_code == 200, f"Login failed: {login_resp.text}"
    
    token_data = login_resp.json()
    access_token = token_data["accessToken"]
    return access_token


def test_get_todo_by_id():
    # Setup: Register and login to get a valid token
    access_token = _register_and_login()
    headers = {"Authorization": f"Bearer {access_token}"}
    
    # Create a todo
    todo_title = "Test Todo Title"
    todo_is_complete = False
    create_resp = requests.post(
        f"{BASE_URL}/todos",
        headers=headers,
        json={"title": todo_title, "isComplete": todo_is_complete}
    )
    assert create_resp.status_code == 201, f"Todo creation failed: {create_resp.text}"
    
    created_todo = create_resp.json()
    todo_id = created_todo["id"]
    
    # Test 1: GET /todos/{id} returns 200 when todo exists
    get_resp = requests.get(
        f"{BASE_URL}/todos/{todo_id}",
        headers=headers
    )
    assert get_resp.status_code == 200, f"Expected 200, got {get_resp.status_code}: {get_resp.text}"
    
    # Test 2: Response body contains a TodoItem object
    response_data = get_resp.json()
    assert isinstance(response_data, dict), "Response body should be a JSON object"
    
    # Test 3: 'id' field matches the requested ID
    assert response_data["id"] == todo_id, f"Expected id {todo_id}, got {response_data['id']}"
    
    # Test 4: 'title' field matches the created title
    assert response_data["title"] == todo_title, f"Expected title '{todo_title}', got '{response_data['title']}'"
    
    # Test 5: 'isComplete' field matches the created status
    assert response_data["isComplete"] == todo_is_complete, f"Expected isComplete {todo_is_complete}, got {response_data['isComplete']}"
    
    # Test 6: GET /todos/{id} returns 404 when todo ID does not exist
    non_existent_id = 999999999
    not_found_resp = requests.get(
        f"{BASE_URL}/todos/{non_existent_id}",
        headers=headers
    )
    assert not_found_resp.status_code == 404, f"Expected 404 for non-existent todo, got {not_found_resp.status_code}"
    
    # Test 7: GET /todos/{id} returns 401 when no valid authentication token is provided
    unauth_resp = requests.get(
        f"{BASE_URL}/todos/{todo_id}"
    )
    assert unauth_resp.status_code == 401, f"Expected 401 for unauthenticated request, got {unauth_resp.status_code}"
    
    # Cleanup: Delete the created todo
    delete_resp = requests.delete(
        f"{BASE_URL}/todos/{todo_id}",
        headers=headers
    )
    # We don't assert on cleanup status as it's not part of the planned assertions
