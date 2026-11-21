import pytest
import requests

BASE_URL = "http://localhost:5000"


def test_user_b_cannot_delete_user_a_todo():
    # Register userA
    user_a = {"email": "userA@example.com", "password": "password123"}
    resp = requests.post(f"{BASE_URL}/users/register", json=user_a)
    assert resp.status_code == 200

    # Register userB
    user_b = {"email": "userB@example.com", "password": "password123"}
    resp = requests.post(f"{BASE_URL}/users/register", json=user_b)
    assert resp.status_code == 200

    # Login as userA
    resp = requests.post(f"{BASE_URL}/users/login", json=user_a)
    assert resp.status_code == 200
    token_a = resp.json()["accessToken"]
    assert token_a

    # Login as userB
    resp = requests.post(f"{BASE_URL}/users/login", json=user_b)
    assert resp.status_code == 200
    token_b = resp.json()["accessToken"]
    assert token_b

    # Create a todo as userA
    todo_payload = {"title": "Test Todo", "isComplete": False}
    headers_a = {"Authorization": f"Bearer {token_a}"}
    resp = requests.post(f"{BASE_URL}/todos", json=todo_payload, headers=headers_a)
    assert resp.status_code == 201
    todo = resp.json()
    todo_id = todo["id"]
    assert todo_id is not None

    # Delete userA's todo as userB
    headers_b = {"Authorization": f"Bearer {token_b}"}
    resp = requests.delete(f"{BASE_URL}/todos/{todo_id}", headers=headers_b)
    assert resp.status_code == 404

    # Retrieve userA's todo as userA
    resp = requests.get(f"{BASE_URL}/todos/{todo_id}", headers=headers_a)
    assert resp.status_code == 200
    retrieved_todo = resp.json()
    assert retrieved_todo["id"] == todo_id
