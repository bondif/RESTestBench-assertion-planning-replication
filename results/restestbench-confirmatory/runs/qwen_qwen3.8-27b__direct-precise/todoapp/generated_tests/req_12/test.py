import pytest
import requests
import uuid


BASE_URL = "http://localhost:5000"


def test_user_b_cannot_modify_user_a_todo():
    # Generate unique email addresses to avoid conflicts
    unique_id = str(uuid.uuid4())
    user_a_email = f"user_a_{unique_id}@test.com"
    user_b_email = f"user_b_{unique_id}@test.com"
    password = "TestPassword123!"

    # Step 1: Register UserA
    register_a_response = requests.post(
        f"{BASE_URL}/users/register",
        json={"email": user_a_email, "password": password}
    )
    assert register_a_response.status_code == 200, f"UserA registration failed: {register_a_response.text}"

    # Step 2: Register UserB
    register_b_response = requests.post(
        f"{BASE_URL}/users/register",
        json={"email": user_b_email, "password": password}
    )
    assert register_b_response.status_code == 200, f"UserB registration failed: {register_b_response.text}"

    # Step 3: Login as UserA
    login_a_response = requests.post(
        f"{BASE_URL}/users/login",
        json={"email": user_a_email, "password": password}
    )
    assert login_a_response.status_code == 200, f"UserA login failed: {login_a_response.text}"
    user_a_token = login_a_response.json()["accessToken"]
    assert user_a_token, "UserA access token is empty"

    # Step 4: Login as UserB
    login_b_response = requests.post(
        f"{BASE_URL}/users/login",
        json={"email": user_b_email, "password": password}
    )
    assert login_b_response.status_code == 200, f"UserB login failed: {login_b_response.text}"
    user_b_token = login_b_response.json()["accessToken"]
    assert user_b_token, "UserB access token is empty"

    # Step 5: UserA creates a todo
    create_todo_response = requests.post(
        f"{BASE_URL}/todos",
        json={"title": "UserA Todo", "isComplete": False},
        headers={"Authorization": f"Bearer {user_a_token}"}
    )
    assert create_todo_response.status_code == 201, f"Todo creation failed: {create_todo_response.text}"
    todo_data = create_todo_response.json()
    assert "id" in todo_data, "Todo ID not found in response"
    todo_id = todo_data["id"]
    assert todo_data["title"] == "UserA Todo", f"Todo title mismatch: {todo_data['title']}"

    # Step 6: UserB attempts to update UserA's todo
    update_response = requests.put(
        f"{BASE_URL}/todos/{todo_id}",
        json={"id": todo_id, "title": "Hacked", "isComplete": False},
        headers={"Authorization": f"Bearer {user_b_token}"}
    )
    assert update_response.status_code == 404, f"Expected 404 but got {update_response.status_code}: {update_response.text}"

    # Step 7: UserA verifies the todo title is unchanged
    get_todo_response = requests.get(
        f"{BASE_URL}/todos/{todo_id}",
        headers={"Authorization": f"Bearer {user_a_token}"}
    )
    assert get_todo_response.status_code == 200, f"Failed to get todo: {get_todo_response.text}"
    todo_after = get_todo_response.json()
    assert todo_after["title"] == "UserA Todo", f"Todo title was changed: {todo_after['title']}"
    assert todo_after["id"] == todo_id, "Todo ID mismatch after verification"
