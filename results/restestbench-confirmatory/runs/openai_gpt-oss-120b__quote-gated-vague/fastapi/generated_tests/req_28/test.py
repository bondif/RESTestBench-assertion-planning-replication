import uuid
import requests
import pytest

BASE_URL = "http://localhost:8000"


def login_as_superuser():
    """Obtain an access token for the superuser."""
    resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={
            "username": "admin@example.com",
            "password": "password123",
        },
    )
    # structural pre‑condition: the response must contain an access token
    token = resp.json().get("access_token")
    assert token, "login response does not contain an access_token"
    return token


def create_user(token: str, email: str, password: str, full_name: str):
    """Create a new user using the superuser token."""
    headers = {"Authorization": f"Bearer {token}"}
    payload = {
        "email": email,
        "password": password,
        "full_name": full_name,
    }
    resp = requests.post(f"{BASE_URL}/api/v1/users/", json=payload, headers=headers)
    # structural pre‑condition: creation endpoint should return a user object
    assert resp.status_code == 200, f"user creation failed: {resp.status_code}"
    return resp.json()


def get_all_users(token: str):
    """Retrieve the list of all users."""
    headers = {"Authorization": f"Bearer {token}"}
    resp = requests.get(f"{BASE_URL}/api/v1/users/", headers=headers)
    # structural pre‑condition: response must follow UsersPublic schema
    assert resp.status_code == 200, f"get users failed: {resp.status_code}"
    data = resp.json()
    assert isinstance(data, dict), "users response is not a dict"
    assert "data" in data and "count" in data, "users response missing required keys"
    return data


def random_email():
    return f"user-{uuid.uuid4().hex[:8]}@example.com"


def random_password():
    # simple deterministic password that satisfies the schema (min 8 chars)
    return "Passw0rd!"


def random_full_name():
    return f"Test User {uuid.uuid4().hex[:4]}"


def test_superuser_creates_two_users_and_retrieves_all():
    # 1. Log in as superuser
    token = login_as_superuser()

    # 2. Create two random users
    user1 = create_user(
        token,
        email=random_email(),
        password=random_password(),
        full_name=random_full_name(),
    )
    user2 = create_user(
        token,
        email=random_email(),
        password=random_password(),
        full_name=random_full_name(),
    )

    # 3. Retrieve all users
    users = get_all_users(token)

    # Minimal verification – we already asserted structural shape above.
    # No further assertions about the content of `users` are made,
    # respecting the empty `planned_assertions` list.
