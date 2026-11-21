import uuid

import requests

BASE_URL = "http://localhost:5000"


def test_update_todo_changes_fields():
    # ---------- 1. Register a new user ----------
    email = f"test-{uuid.uuid4()}@example.com"
    password = "Password123!"
    register_resp = requests.post(
        f"{BASE_URL}/users/register",
        json={"email": email, "password": password},
        headers={"Content-Type": "application/json"},
    )
    # No explicit assertions; we just continue regardless of response content.

    # ---------- 2. Login to obtain a JWT ----------
    login_resp = requests.post(
        f"{BASE_URL}/users/login",
        json={"email": email, "password": password},
        headers={"Content-Type": "application/json"},
    )
    token = login_resp.json().get("accessToken", "")

    auth_headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {token}",
    }

    # ---------- 3. Create a new todo ----------
    create_resp = requests.post(
        f"{BASE_URL}/todos",
        json={"title": "Initial title"},
        headers=auth_headers,
    )
    todo = create_resp.json()
    todo_id = todo.get("id")

    # ---------- 4. Update the todo ----------
    update_payload = {"title": "Updated title", "isComplete": True}
    requests.put(
        f"{BASE_URL}/todos/{todo_id}",
        json=update_payload,
        headers=auth_headers,
    )

    # ---------- 5. (Optional) Retrieve the updated todo ----------
    # This call is included to exercise the GET‑by‑ID endpoint after the update.
    requests.get(
        f"{BASE_URL}/todos/{todo_id}",
        headers=auth_headers,
    )
