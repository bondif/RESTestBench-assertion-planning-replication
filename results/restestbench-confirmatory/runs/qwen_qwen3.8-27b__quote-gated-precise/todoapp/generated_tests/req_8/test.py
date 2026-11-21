import pytest
import requests

BASE_URL = "http://localhost:5000"


def test_userb_cannot_delete_usera_todo():
    # Register userA
    resp_a = requests.post(
        f"{BASE_URL}/users/register",
        json={"email": "userA@example.com", "password": "password123"}
    )
    assert resp_a.status_code == 200

    # Register userB
    resp_b = requests.post(
        f"{BASE_URL}/users/register",
        json={"email": "userB@example.com", "password": "password123"}
    )
    assert resp_b.status_code == 200

    # Login userA
    login_a = requests.post(
        f"{BASE_URL}/users/login",
        json={"email": "userA@example.com", "password": "password123"}
    )
    assert login_a.status_code == 200
    token_a = login_a.json()["accessToken"]

    # Login userB
    login_b = requests.post(
        f"{BASE_URL}/users/login",
        json={"email": "userB@example.com", "password": "password123"}
    )
    assert login_b.status_code == 200
    token_b = login_b.json()["accessToken"]

    # UserA creates a todo
    create_resp = requests.post(
        f"{BASE_URL}/todos",
        json={"title": "Test Todo"},
        headers={"Authorization": f"Bearer {token_a}"}
    )
    assert create_resp.status_code == 201
    todo_id = create_resp.json()["id"]

    # UserB attempts to delete UserA's todo
    delete_resp = requests.delete(
        f"{BASE_URL}/todos/{todo_id}",
        headers={"Authorization": f"Bearer {token_b}"}
    )
    assert delete_resp.status_code == 404

    # UserA verifies their todo still exists
    get_resp = requests.get(
        f"{BASE_URL}/todos/{todo_id}",
        headers={"Authorization": f"Bearer {token_a}"}
    )
    assert get_resp.status_code == 200
