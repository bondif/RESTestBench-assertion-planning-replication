import uuid

import pytest
import requests

BASE_URL = "http://localhost:5000"


def test_create_delete_todo_flow():
    # ---------- Register ----------
    email = f"user-{uuid.uuid4()}@example.com"
    password = "Password123!"
    register_resp = requests.post(
        f"{BASE_URL}/users/register",
        json={"email": email, "password": password},
    )
    assert register_resp.status_code == 200, "User registration should succeed (200)"

    # ---------- Login ----------
    login_resp = requests.post(
        f"{BASE_URL}/users/login",
        json={"email": email, "password": password},
    )
    assert login_resp.status_code == 200, "Login should succeed (200)"
    login_json = login_resp.json()
    assert "accessToken" in login_json, "Login response must contain accessToken"
    token = login_json["accessToken"]
    auth_header = {"Authorization": f"Bearer {token}"}

    # ---------- Create Todo ----------
    todo_payload = {"title": "Todo to Delete"}
    create_resp = requests.post(
        f"{BASE_URL}/todos",
        json=todo_payload,
        headers=auth_header,
    )
    assert create_resp.status_code == 201, "Todo creation should succeed (201)"
    todo_json = create_resp.json()
    assert "id" in todo_json and isinstance(todo_json["id"], int), "Created todo must contain integer id"
    todo_id = todo_json["id"]

    # ---------- Delete Todo ----------
    delete_resp = requests.delete(
        f"{BASE_URL}/todos/{todo_id}",
        headers=auth_header,
    )
    assert delete_resp.status_code == 200, "Todo deletion should succeed (200)"

    # ---------- Verify Deletion ----------
    get_resp = requests.get(
        f"{BASE_URL}/todos/{todo_id}",
        headers=auth_header,
    )
    assert get_resp.status_code == 404, "Fetching a deleted todo should return 404"
