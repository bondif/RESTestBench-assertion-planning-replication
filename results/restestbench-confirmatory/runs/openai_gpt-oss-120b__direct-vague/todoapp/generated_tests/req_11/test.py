import uuid
import requests

BASE_URL = "http://localhost:5000"


def test_update_nonexistent_todo_returns_404():
    # ---------- 1. Register a new user ----------
    email = f"test_{uuid.uuid4().hex}@example.com"
    password = "TestPass123!"
    register_resp = requests.post(
        f"{BASE_URL}/users/register",
        json={"email": email, "password": password},
        timeout=5,
    )
    assert register_resp.status_code == 200, f"Register failed: {register_resp.text}"

    # ---------- 2. Login to obtain JWT ----------
    login_resp = requests.post(
        f"{BASE_URL}/users/login",
        json={"email": email, "password": password},
        timeout=5,
    )
    assert login_resp.status_code == 200, f"Login failed: {login_resp.text}"
    login_json = login_resp.json()
    assert isinstance(login_json, dict), "Login response is not JSON object"
    assert "accessToken" in login_json, "accessToken missing in login response"
    token = login_json["accessToken"]
    auth_headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}

    # ---------- 3. Create a temporary todo ----------
    create_resp = requests.post(
        f"{BASE_URL}/todos",
        headers=auth_headers,
        json={"title": "temp todo"},
        timeout=5,
    )
    assert create_resp.status_code == 201, f"Todo creation failed: {create_resp.text}"
    todo = create_resp.json()
    assert isinstance(todo, dict), "Created todo response is not JSON object"
    assert "id" in todo and isinstance(todo["id"], int), "Created todo missing integer id"
    todo_id = todo["id"]

    # ---------- 4. Delete the todo so the ID becomes non‑existent ----------
    delete_resp = requests.delete(
        f"{BASE_URL}/todos/{todo_id}",
        headers=auth_headers,
        timeout=5,
    )
    assert delete_resp.status_code == 200, f"Todo deletion failed: {delete_resp.text}"

    # ---------- 5. Attempt to update the now‑non‑existent todo ----------
    update_payload = {"title": "updated title", "isComplete": True}
    update_resp = requests.put(
        f"{BASE_URL}/todos/{todo_id}",
        headers=auth_headers,
        json=update_payload,
        timeout=5,
    )
    # Expected behavior: 404 Not Found
    assert update_resp.status_code == 404, (
        f"Expected 404 when updating non‑existent todo, got {update_resp.status_code}. "
        f"Response body: {update_resp.text}"
    )
