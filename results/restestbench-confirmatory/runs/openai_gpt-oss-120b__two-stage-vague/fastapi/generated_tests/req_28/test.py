import uuid
import requests

BASE_URL = "http://localhost:8000"


def _login_as_superuser():
    """Obtain an access token for the superuser."""
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    payload = {
        "username": "admin@example.com",
        "password": "password123",
    }
    # The endpoint expects form‑encoded data
    resp = requests.post(login_url, data=payload)
    resp.raise_for_status()
    return resp.json()["access_token"]


def _create_user(token: str, email: str, password: str):
    """Create a new user using the superuser token."""
    url = f"{BASE_URL}/api/v1/users/"
    headers = {"Authorization": f"Bearer {token}"}
    payload = {
        "email": email,
        "password": password,
    }
    resp = requests.post(url, json=payload, headers=headers)
    resp.raise_for_status()
    return resp.json()


def _list_users(token: str):
    """Retrieve the list of users."""
    url = f"{BASE_URL}/api/v1/users/"
    headers = {"Authorization": f"Bearer {token}"}
    resp = requests.get(url, headers=headers)
    resp.raise_for_status()
    return resp.json()


def test_superuser_creates_two_users_and_retrieves_all():
    # 1. Log in as the superuser
    token = _login_as_superuser()

    # 2. Create two random users
    for _ in range(2):
        random_email = f"user_{uuid.uuid4().hex[:8]}@example.com"
        random_password = "Password123!"  # meets the password policy
        _create_user(token, random_email, random_password)

    # 3. Retrieve all users
    _list_users(token)
