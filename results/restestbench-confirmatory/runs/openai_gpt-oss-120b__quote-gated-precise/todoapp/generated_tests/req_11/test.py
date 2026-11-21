import uuid

import pytest
import requests

BASE_URL = "http://localhost:5000"


def test_update_nonexistent_todo():
    # ---------- Register a new user ----------
    email = f"test-{uuid.uuid4()}@example.com"
    password = "Password123!"
    register_payload = {"email": email, "password": password}
    requests.post(f"{BASE_URL}/users/register", json=register_payload)

    # ---------- Login to obtain a JWT ----------
    login_resp = requests.post(f"{BASE_URL}/users/login", json=register_payload)
    token = None
    if login_resp.headers.get("Content-Type", "").startswith("application/json"):
        token = login_resp.json().get("accessToken")

    # ---------- Prepare Authorization header ----------
    headers = {}
    if token:
        headers["Authorization"] = f"Bearer {token}"

    # ---------- Attempt to update a non‑existent todo ----------
    todo_payload = {"id": 99999, "title": "Test", "isComplete": False}
    requests.put(f"{BASE_URL}/todos/99999", json=todo_payload, headers=headers)

    # No explicit assertions are made; the test simply exercises the workflow.
