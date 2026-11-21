import uuid

import pytest
import requests

BASE_URL = "http://localhost:5000"


def _random_email():
    """Generate a unique email address for test isolation."""
    return f"user-{uuid.uuid4().hex[:8]}@example.com"


def test_todo_access_isolation_between_users():
    # ----------------------------------------------------------------------
    # 1. Register userA
    # ----------------------------------------------------------------------
    user_a = {"email": _random_email(), "password": "Password123!"}
    resp = requests.post(f"{BASE_URL}/users/register", json=user_a)
    assert resp.status_code == 200  # userA registration succeeded

    # ----------------------------------------------------------------------
    # 2. Register userB
    # ----------------------------------------------------------------------
    user_b = {"email": _random_email(), "password": "Password123!"}
    resp = requests.post(f"{BASE_URL}/users/register", json=user_b)
    assert resp.status_code == 200  # userB registration succeeded

    # ----------------------------------------------------------------------
    # 3. Login userA and obtain JWT
    # ----------------------------------------------------------------------
    resp = requests.post(f"{BASE_URL}/users/login", json=user_a)
    assert resp.status_code == 200  # login succeeded for userA
    token_a = resp.json().get("accessToken")
    assert isinstance(token_a, str) and token_a  # token present

    # ----------------------------------------------------------------------
    # 4. Login userB and obtain JWT
    # ----------------------------------------------------------------------
    resp = requests.post(f"{BASE_URL}/users/login", json=user_b)
    assert resp.status_code == 200  # login succeeded for userB
    token_b = resp.json().get("accessToken")
    assert isinstance(token_b, str) and token_b  # token present

    # ----------------------------------------------------------------------
    # 5. UserA creates a todo
    # ----------------------------------------------------------------------
    todo_payload = {"title": "UserA's secret todo"}
    headers_a = {"Authorization": f"Bearer {token_a}"}
    resp = requests.post(f"{BASE_URL}/todos", json=todo_payload, headers=headers_a)
    assert resp.status_code == 201  # todo creation succeeded
    todo_data = resp.json()
    todo_id = todo_data.get("id")
    assert isinstance(todo_id, int)  # id is a non‑null integer

    # ----------------------------------------------------------------------
    # 6. UserB attempts to fetch UserA's todo
    # ----------------------------------------------------------------------
    headers_b = {"Authorization": f"Bearer {token_b}"}
    resp = requests.get(f"{BASE_URL}/todos/{todo_id}", headers=headers_b)
    assert resp.status_code == 404  # userB cannot access userA's todo
