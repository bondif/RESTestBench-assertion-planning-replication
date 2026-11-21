import pytest
import requests
import uuid
import time

BASE_URL = "http://localhost:8000"


def get_token(username: str, password: str) -> str:
    """Obtain OAuth2 access token for given credentials."""
    url = f"{BASE_URL}/api/v1/login/access-token"
    payload = {
        "username": username,
        "password": password,
        # grant_type defaults to "password" per spec; omit to let server handle it
    }
    resp = requests.post(url, data=payload)
    assert resp.status_code == 200, f"Login failed: {resp.text}"
    data = resp.json()
    assert "access_token" in data, "Token response missing 'access_token'"
    assert isinstance(data["access_token"], str), "'access_token' is not a string"
    return data["access_token"]


def create_user(token: str, email: str, password: str, full_name: str = "Test User") -> dict:
    """Create a new user using the superuser token."""
    url = f"{BASE_URL}/api/v1/users/"
    headers = {"Authorization": f"Bearer {token}"}
    payload = {
        "email": email,
        "password": password,
        "full_name": full_name,
        "is_active": True,
        "is_superuser": False,
    }
    resp = requests.post(url, json=payload, headers=headers)
    assert resp.status_code == 200, f"User creation failed: {resp.text}"
    data = resp.json()
    # Verify required fields
    for field in ("email", "id"):
        assert field in data, f"Created user missing field '{field}'"
    assert data["email"] == email, "Created user email mismatch"
    assert isinstance(data["id"], str), "User id is not a string"
    return data


def delete_user(token: str, user_id: str) -> dict:
    """Delete a user by ID using the superuser token."""
    url = f"{BASE_URL}/api/v1/users/{user_id}"
    headers = {"Authorization": f"Bearer {token}"}
    resp = requests.delete(url, headers=headers)
    assert resp.status_code == 200, f"User deletion failed: {resp.text}"
    data = resp.json()
    assert "message" in data, "Delete response missing 'message'"
    assert isinstance(data["message"], str), "'message' is not a string"
    return data


def generate_unique_email() -> str:
    """Generate a unique email address for testing."""
    timestamp = int(time.time() * 1000)
    unique_part = uuid.uuid4().hex[:6]
    return f"testuser_{unique_part}_{timestamp}@example.com"


def test_superuser_can_delete_user():
    # 1. Authenticate as superuser
    superuser_token = get_token("admin@example.com", "password123")

    # 2. Register a new user (the target for deletion)
    test_email = generate_unique_email()
    test_password = "TestPass123!"
    created_user = create_user(superuser_token, test_email, test_password)

    user_id = created_user["id"]
    assert isinstance(user_id, str) and len(user_id) > 0, "Invalid user ID returned"

    # 3. Delete the newly created user using superuser privileges
    delete_response = delete_user(superuser_token, user_id)

    # 4. Verify delete response message indicates success (exact wording may vary)
    assert delete_response["message"].lower().find("deleted") != -1, (
        f"Unexpected delete message: {delete_response['message']}"
    )
