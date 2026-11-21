import pytest
import requests

BASE_URL = "http://localhost:5000"


def test_userb_cannot_access_usera_todo():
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
    todo_id = resp.json()["id"]
    assert todo_id is not None

    # Retrieve userA's todo by ID using userB's token
    headers_b = {"Authorization": f"Bearer {token_b}"}
    resp = requests.get(f"{BASE_URL}/todos/{todo_id}", headers=headers_b)
    assert resp.status_code == 404
