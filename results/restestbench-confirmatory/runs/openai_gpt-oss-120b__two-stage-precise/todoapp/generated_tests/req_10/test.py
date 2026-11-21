import uuid

import pytest
import requests

BASE_URL = "http://localhost:5000"


def random_email() -> str:
    """Generate a unique email address for each test run."""
    return f"user-{uuid.uuid4()}@example.com"


def test_update_todo_with_mismatched_id_returns_400():
    # ---------- Register ----------
    register_payload = {
        "email": random_email(),
        "password": "Secret123!"
    }
    reg_resp = requests.post(f"{BASE_URL}/users/register", json=register_payload)
    assert reg_resp.status_code == 200, "User registration should succeed (200)"

    # ---------- Login ----------
    login_resp = requests.post(f"{BASE_URL}/users/login", json=register_payload)
    assert login_resp.status_code == 200, "Login should succeed (200)"
    login_json = login_resp.json()
    # Access token must be present according to AccessTokenResponse schema
    assert "accessToken" in login_json and isinstance(login_json["accessToken"], str)
    token = login_json["accessToken"]
    auth_header = {"Authorization": f"Bearer {token}"}

    # ---------- Create Todo ----------
    todo_payload = {"title": "Initial Todo"}
    create_resp = requests.post(f"{BASE_URL}/todos", json=todo_payload, headers=auth_header)
    assert create_resp.status_code == 201, "Todo creation should succeed (201)"
    created_todo = create_resp.json()
    # The created todo must contain an integer id per TodoItem schema
    assert "id" in created_todo and isinstance(created_todo["id"], int)
    todo_id = created_todo["id"]

    # ---------- Update Todo with mismatched ID ----------
    mismatched_payload = {
        "id": todo_id + 1,          # Y different from X
        "title": "Updated Title",
        "isComplete": False
    }
    update_resp = requests.put(
        f"{BASE_URL}/todos/{todo_id}",
        json=mismatched_payload,
        headers=auth_header,
    )
    # The API should reject the request with a 400 Bad Request due to ID mismatch
    assert update_resp.status_code == 400, "Mismatched‑ID update must return exactly 400"
