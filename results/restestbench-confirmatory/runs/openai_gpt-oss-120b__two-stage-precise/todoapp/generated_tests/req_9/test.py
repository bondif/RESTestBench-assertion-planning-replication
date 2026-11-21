import uuid

import pytest
import requests

BASE_URL = "http://localhost:5000"


def _random_email() -> str:
    """Generate a unique email address for each test run."""
    return f"test_{uuid.uuid4().hex}@example.com"


def test_todo_update_flow():
    # ---------- Register ----------
    email = _random_email()
    password = "Password123!"
    register_resp = requests.post(
        f"{BASE_URL}/users/register",
        json={"email": email, "password": password},
    )
    # No assertions per the empty planned_assertions list

    # ---------- Login ----------
    login_resp = requests.post(
        f"{BASE_URL}/users/login",
        json={"email": email, "password": password},
    )
    token = login_resp.json().get("accessToken")
    auth_headers = {"Authorization": f"Bearer {token}"}

    # ---------- Create Todo ----------
    create_resp = requests.post(
        f"{BASE_URL}/todos",
        json={"title": "Original Todo"},
        headers=auth_headers,
    )
    todo_id = create_resp.json().get("id")

    # ---------- Update Todo ----------
    update_payload = {
        "id": todo_id,
        "title": "Updated Todo",
        "isComplete": True,
    }
    requests.put(
        f"{BASE_URL}/todos/{todo_id}",
        json=update_payload,
        headers=auth_headers,
    )

    # ---------- Retrieve Todo ----------
    requests.get(
        f"{BASE_URL}/todos/{todo_id}",
        headers=auth_headers,
    )
