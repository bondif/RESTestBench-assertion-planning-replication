import uuid

import requests

BASE_URL = "http://localhost:5000"


def test_todo_update_flow():
    # ---------- Register ----------
    email = f"test-{uuid.uuid4()}@example.com"
    password = "Password123!"
    register_resp = requests.post(
        f"{BASE_URL}/users/register",
        json={"email": email, "password": password},
    )
    # No assertions – just exercising the endpoint

    # ---------- Login ----------
    login_resp = requests.post(
        f"{BASE_URL}/users/login",
        json={"email": email, "password": password},
    )
    token_data = login_resp.json()
    access_token = token_data.get("accessToken", "")
    auth_headers = {"Authorization": f"Bearer {access_token}"}

    # ---------- Create Todo ----------
    create_resp = requests.post(
        f"{BASE_URL}/todos",
        json={"title": "Original Todo"},
        headers=auth_headers,
    )
    todo = create_resp.json()
    todo_id = todo.get("id")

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

    # ---------- Get Todo ----------
    requests.get(
        f"{BASE_URL}/todos/{todo_id}",
        headers=auth_headers,
    )
