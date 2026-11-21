import uuid

import pytest
import requests


BASE_URL = "http://localhost:5000"


def _register_user(email: str, password: str) -> requests.Response:
    url = f"{BASE_URL}/users/register"
    payload = {"email": email, "password": password}
    return requests.post(url, json=payload)


def _login_user(email: str, password: str) -> str:
    url = f"{BASE_URL}/users/login"
    payload = {"email": email, "password": password}
    resp = requests.post(url, json=payload)
    assert resp.status_code == 200, f"Login failed: {resp.status_code} {resp.text}"
    data = resp.json()
    # Ensure required fields are present and of correct type
    assert isinstance(data, dict), "Login response is not a JSON object"
    assert "accessToken" in data, "accessToken missing in login response"
    assert isinstance(data["accessToken"], str), "accessToken is not a string"
    token_type = data.get("tokenType", "Bearer")
    assert isinstance(token_type, str), "tokenType is not a string"
    return f"{token_type} {data['accessToken']}"


@pytest.mark.parametrize("nonexistent_id", [99999])
def test_get_nonexistent_todo_returns_404(nonexistent_id: int):
    # ----- Arrange: create a fresh user -----
    test_email = f"test_{uuid.uuid4().hex}@example.com"
    test_password = "TestPass123!"

    # Register
    reg_resp = _register_user(test_email, test_password)
    assert reg_resp.status_code == 200, f"Registration failed: {reg_resp.status_code} {reg_resp.text}"

    # Login and obtain bearer token
    auth_header = _login_user(test_email, test_password)

    # ----- Act: request a todo that does not exist -----
    todo_url = f"{BASE_URL}/todos/{nonexistent_id}"
    get_resp = requests.get(todo_url, headers={"Authorization": auth_header})

    # ----- Assert: 404 Not Found with correct response type -----
    assert get_resp.status_code == 404, f"Expected 404, got {get_resp.status_code}"
    # The spec does not define a response body for 404, but ensure it's JSON if present
    if get_resp.content:
        try:
            body = get_resp.json()
            assert isinstance(body, dict), "404 response body is not a JSON object"
        except ValueError:
            pytest.fail("404 response is not valid JSON")
