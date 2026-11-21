import pytest
import requests

BASE_URL = "http://localhost:5000"


def test_userb_cannot_update_usera_todo():
    # Register userA
    resp = requests.post(
        f"{BASE_URL}/users/register",
        json={"email": "userA@example.com", "password": "password123"}
    )
    assert resp.status_code == 200

    # Register userB
    resp = requests.post(
        f"{BASE_URL}/users/register",
        json={"email": "userB@example.com", "password": "password123"}
    )
    assert resp.status_code == 200

    # Login userA
    resp = requests.post(
        f"{BASE_URL}/users/login",
        json={"email": "userA@example.com", "password": "password123"}
    )
    assert resp.status_code == 200
    user_a_token = resp.json()["accessToken"]

    # Login userB
    resp = requests.post(
        f"{BASE_URL}/users/login",
        json={"email": "userB@example.com", "password": "password123"}
    )
    assert resp.status_code == 200
    user_b_token = resp.json()["accessToken"]

    # UserA creates a todo
    resp = requests.post(
        f"{BASE_URL}/todos",
        headers={"Authorization": f"Bearer {user_a_token}"},
        json={"title": "UserA Todo", "isComplete": False}
    )
    assert resp.status_code == 201
    todo_id = resp.json()["id"]

    # UserB attempts to update UserA's todo
    resp = requests.put(
        f"{BASE_URL}/todos/{todo_id}",
        headers={"Authorization": f"Bearer {user_b_token}"},
        json={"id": todo_id, "title": "Hacked", "isComplete": False}
    )
    assert resp.status_code == 404

    # UserA verifies the title is still 'UserA Todo'
    resp = requests.get(
        f"{BASE_URL}/todos/{todo_id}",
        headers={"Authorization": f"Bearer {user_a_token}"}
    )
    assert resp.status_code == 200
    assert resp.json()["title"] == "UserA Todo"
