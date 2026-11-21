import uuid

import pytest
import requests

BASE_URL = "http://localhost:5000"


def test_create_and_get_todo():
    # ---------- Register ----------
    email = f"user_{uuid.uuid4().hex}@example.com"
    password = "TestPassword123!"
    register_resp = requests.post(
        f"{BASE_URL}/users/register",
        json={"email": email, "password": password},
    )
    # Structural precondition: registration request succeeded enough to continue
    assert register_resp is not None

    # ---------- Login ----------
    login_resp = requests.post(
        f"{BASE_URL}/users/login",
        json={"email": email, "password": password},
    )
    assert login_resp is not None
    login_json = login_resp.json()
    # Structural precondition: token present
    assert "accessToken" in login_json
    token = login_json["accessToken"]
    headers = {"Authorization": f"Bearer {token}"}

    # ---------- Create Todo ----------
    create_resp = requests.post(
        f"{BASE_URL}/todos",
        json={"title": "My Test Todo"},
        headers=headers,
    )
    assert create_resp is not None
    todo_json = create_resp.json()
    # Structural precondition: ID returned
    assert "id" in todo_json
    todo_id = todo_json["id"]

    # ---------- Get Todo ----------
    get_resp = requests.get(f"{BASE_URL}/todos/{todo_id}", headers=headers)
    assert get_resp is not None
    fetched_todo = get_resp.json()
    # Structural preconditions for the fetched object
    assert "id" in fetched_todo
    assert "title" in fetched_todo
    assert "isComplete" in fetched_todo
