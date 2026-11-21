import uuid

import requests
import pytest


BASE_URL = "http://localhost:5000"


def test_update_todo_with_id_mismatch():
    # ---------- Register a new user ----------
    email = f"user_{uuid.uuid4().hex}@example.com"
    password = "Password123!"
    register_resp = requests.post(
        f"{BASE_URL}/users/register",
        json={"email": email, "password": password},
    )
    # (no assertions – behavior not part of the planned assertions)

    # ---------- Login to obtain a JWT ----------
    login_resp = requests.post(
        f"{BASE_URL}/users/login",
        json={"email": email, "password": password},
    )
    token = login_resp.json()["accessToken"]
    auth_headers = {"Authorization": f"Bearer {token}"}

    # ---------- Create a new todo ----------
    create_resp = requests.post(
        f"{BASE_URL}/todos",
        json={"title": "Sample Todo"},
        headers=auth_headers,
    )
    created_todo = create_resp.json()
    todo_id = created_todo["id"]

    # ---------- Attempt to update the todo with a mismatching ID ----------
    mismatched_id = todo_id + 9999  # ensure a different ID
    requests.put(
        f"{BASE_URL}/todos/{todo_id}",
        json={"id": mismatched_id, "title": "Updated Title", "isComplete": False},
        headers=auth_headers,
    )
    # No assertions are made because the planned_assertions list is empty.
