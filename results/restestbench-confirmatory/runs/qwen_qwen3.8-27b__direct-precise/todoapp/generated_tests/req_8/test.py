import pytest
import requests
import uuid


BASE_URL = "http://localhost:5000"


def test_user_b_cannot_delete_user_a_todo():
    # Generate unique email addresses to avoid conflicts
    unique_id = str(uuid.uuid4())
    user_a_email = f"user_a_{unique_id}@test.com"
    user_b_email = f"user_b_{unique_id}@test.com"
    password = "TestPassword123!"

    # Step 1: Register UserA
    register_a_payload = {
        "email": user_a_email,
        "password": password
    }
    resp = requests.post(f"{BASE_URL}/users/register", json=register_a_payload)
    assert resp.status_code == 200, f"UserA registration failed: {resp.status_code} - {resp.text}"

    # Step 2: Register UserB
    register_b_payload = {
        "email": user_b_email,
        "password": password
    }
    resp = requests.post(f"{BASE_URL}/users/register", json=register_b_payload)
    assert resp.status_code == 200, f"UserB registration failed: {resp.status_code} - {resp.text}"

    # Step 3: Login as UserA
    login_a_payload = {
        "email": user_a_email,
        "password": password
    }
    resp = requests.post(f"{BASE_URL}/users/login", json=login_a_payload)
    assert resp.status_code == 200, f"UserA login failed: {resp.status_code} - {resp.text}"
    token_a = resp.json().get("accessToken")
    assert token_a is not None, "UserA login response missing accessToken"
    headers_a = {"Authorization": f"Bearer {token_a}"}

    # Step 4: Login as UserB
    login_b_payload = {
        "email": user_b_email,
        "password": password
    }
    resp = requests.post(f"{BASE_URL}/users/login", json=login_b_payload)
    assert resp.status_code == 200, f"UserB login failed: {resp.status_code} - {resp.text}"
    token_b = resp.json().get("accessToken")
    assert token_b is not None, "UserB login response missing accessToken"
    headers_b = {"Authorization": f"Bearer {token_b}"}

    # Step 5: UserA creates a todo
    todo_payload = {
        "title": "Test Todo for UserA",
        "isComplete": False
    }
    resp = requests.post(f"{BASE_URL}/todos", json=todo_payload, headers=headers_a)
    assert resp.status_code == 201, f"UserA todo creation failed: {resp.status_code} - {resp.text}"
    todo_data = resp.json()
    todo_id = todo_data.get("id")
    assert todo_id is not None, "Created todo response missing id"
    assert isinstance(todo_id, int), "Todo id should be an integer"

    # Step 6: UserB attempts to delete UserA's todo
    resp = requests.delete(f"{BASE_URL}/todos/{todo_id}", headers=headers_b)
    assert resp.status_code == 404, f"Expected 404 when UserB tries to delete UserA's todo, got {resp.status_code} - {resp.text}"

    # Step 7: UserA verifies their todo still exists
    resp = requests.get(f"{BASE_URL}/todos/{todo_id}", headers=headers_a)
    assert resp.status_code == 200, f"Expected 200 when UserA gets their todo, got {resp.status_code} - {resp.text}"
    todo_data = resp.json()
    assert todo_data.get("id") == todo_id, "Returned todo id does not match"
    assert todo_data.get("title") == "Test Todo for UserA", "Returned todo title does not match"
