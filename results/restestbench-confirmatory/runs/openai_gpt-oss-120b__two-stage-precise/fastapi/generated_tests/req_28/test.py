import uuid

import pytest
import requests

BASE_URL = "http://localhost:8000"


def login_as_superuser():
    """Obtain an access token for the superuser."""
    url = f"{BASE_URL}/api/v1/login/access-token"
    payload = {
        "username": "admin@example.com",
        "password": "password123",
    }
    # The endpoint expects form‑encoded data
    response = requests.post(url, data=payload)
    token = response.json()["access_token"]
    return token


def create_user(token: str, email: str, password: str):
    """Create a new user via the public create‑user endpoint."""
    url = f"{BASE_URL}/api/v1/users/"
    headers = {"Authorization": f"Bearer {token}"}
    payload = {
        "email": email,
        "password": password,
    }
    response = requests.post(url, json=payload, headers=headers)
    return response.json()  # contains the created UserPublic object


def list_users(token: str):
    """Retrieve the list of all users."""
    url = f"{BASE_URL}/api/v1/users/"
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.get(url, headers=headers)
    return response.json()  # contains UsersPublic schema


def test_superuser_creates_two_users_and_lists_them():
    # 1. Authenticate as superuser
    access_token = login_as_superuser()

    # 2. Create two distinct users
    user_data = []
    for i in range(2):
        email = f"user{i}_{uuid.uuid4().hex[:8]}@example.com"
        password = f"StrongPass{i}!"
        created = create_user(access_token, email, password)
        user_data.append({"email": email, "id": created["id"]})

    # 3. Retrieve the list of all users
    users_list = list_users(access_token)

    # The test intentionally does not assert on the response content,
    # adhering to the empty `planned_assertions` directive.
    # The calls above exercise the required operations.
