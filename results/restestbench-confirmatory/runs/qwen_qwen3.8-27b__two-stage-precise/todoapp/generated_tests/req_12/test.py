import pytest
import requests

BASE_URL = "http://localhost:5000"


def test_userb_cannot_modify_usera_todo():
    # Register userA
    resp_a_register = requests.post(
        f"{BASE_URL}/users/register",
        json={"email": "userA@example.com", "password": "password123"}
    )
    assert resp_a_register.status_code == 200

    # Register userB
    resp_b_register = requests.post(
        f"{BASE_URL}/users/register",
        json={"email": "userB@example.com", "password": "password123"}
    )
    assert resp_b_register.status_code == 200

    # Login as userA
    resp_a_login = requests.post(
        f"{BASE_URL}/users/login",
        json={"email": "userA@example.com", "password": "password123"}
    )
    assert resp_a_login.status_code == 200
    token_a = resp_a_login.json()["accessToken"]
    assert token_a is not None and len(token_a) > 0

    # Login as userB
    resp_b_login = requests.post(
        f"{BASE_URL}/users/login",
        json={"email": "userB@example.com", "password": "password123"}
    )
    assert resp_b_login.status_code == 200
    token_b = resp_b_login.json()["accessToken"]
    assert token_b is not None and len(token_b) > 0

    # UserA creates a todo
    resp_create = requests.post(
        f"{BASE_URL}/todos",
        headers={"Authorization": f"Bearer {token_a}"},
        json={"title": "UserA Todo", "isComplete": False}
    )
    assert resp_create.status_code == 201
    todo_id = resp_create.json()["id"]
    assert todo_id is not None

    # UserB attempts to update userA's todo
    resp_update = requests.put(
        f"{BASE_URL}/todos/{todo_id}",
        headers={"Authorization": f"Bearer {token_b}"},
        json={"id": todo_id, "title": "Hacked", "isComplete": False}
    )
    assert resp_update.status_code == 404

    # UserA verifies the todo is unchanged
    resp_get = requests.get(
        f"{BASE_URL}/todos/{todo_id}",
        headers={"Authorization": f"Bearer {token_a}"}
    )
    assert resp_get.status_code == 200
    assert resp_get.json()["title"] == "UserA Todo"
