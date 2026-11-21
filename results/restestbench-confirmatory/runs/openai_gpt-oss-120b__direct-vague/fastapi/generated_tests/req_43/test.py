import pytest
import requests

BASE_URL = "http://localhost:8000"


def _login(username: str, password: str) -> str:
    """Return access token for given credentials."""
    resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={"username": username, "password": password},
    )
    assert resp.status_code == 200, f"Login failed: {resp.text}"
    data = resp.json()
    assert "access_token" in data, "Token not present in login response"
    return data["access_token"]


def _get_current_user(token: str) -> dict:
    """Return the current user payload."""
    headers = {"Authorization": f"Bearer {token}"}
    resp = requests.get(f"{BASE_URL}/api/v1/users/me", headers=headers)
    assert resp.status_code == 200, f"Fetching current user failed: {resp.text}"
    user = resp.json()
    # Verify required fields
    assert isinstance(user.get("id"), str), "User id missing or not a string"
    assert isinstance(user.get("email"), str), "User email missing or not a string"
    return user


def _delete_user(user_id: str, token: str) -> requests.Response:
    """Attempt to delete a user by id."""
    headers = {"Authorization": f"Bearer {token}"}
    return requests.delete(f"{BASE_URL}/api/v1/users/{user_id}", headers=headers)


def test_superuser_cannot_self_delete():
    # 1. Authenticate as the superuser
    token = _login(username="admin@example.com", password="password123")

    # 2. Retrieve own user information to obtain the user id
    current_user = _get_current_user(token)
    user_id = current_user["id"]
    assert user_id, "Superuser id should not be empty"

    # 3. Attempt to delete the superuser by their own id
    delete_resp = _delete_user(user_id=user_id, token=token)

    # 4. Verify that deletion is forbidden (status code 403) and response structure
    assert delete_resp.status_code == 403, (
        f"Expected 403 Forbidden when superuser tries to delete self, got "
        f"{delete_resp.status_code}: {delete_resp.text}"
    )
    delete_json = delete_resp.json()
    # The API usually returns a detail field for errors
    assert isinstance(delete_json, dict), "Delete error response is not a JSON object"
    assert "detail" in delete_json, "Delete error response missing 'detail' key"

    # 5. Ensure the superuser still exists after the failed delete attempt
    after_user = _get_current_user(token)
    assert after_user["id"] == user_id, "Superuser id changed after failed delete"
    assert after_user["email"] == current_user["email"], "Superuser email changed after failed delete"
