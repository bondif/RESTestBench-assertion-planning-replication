import pytest
import requests

BASE_URL = "http://localhost:3000/api"


def test_user_registration_uniqueness():
    """
    Exercise the user registration endpoint with:
    1. A unique user.
    2. A duplicate username (different email).
    3. A duplicate email (different username).

    No explicit assertions are made because the planned_assertions list is empty.
    The test simply performs the requests to ensure the API can be exercised.
    """

    # 1. Create a unique user
    payload_unique = {
        "user": {
            "username": "uniqueuser1",
            "email": "unique1@test.com",
            "password": "pass123"
        }
    }
    resp_unique = requests.post(f"{BASE_URL}/users", json=payload_unique)

    # 2. Attempt to create another user with the same username but a different email
    payload_dup_username = {
        "user": {
            "username": "uniqueuser1",          # same username
            "email": "different@test.com",      # different email
            "password": "pass123"
        }
    }
    resp_dup_username = requests.post(f"{BASE_URL}/users", json=payload_dup_username)

    # 3. Attempt to create another user with a different username but the same email
    payload_dup_email = {
        "user": {
            "username": "differentuser",        # different username
            "email": "unique1@test.com",        # same email as first user
            "password": "pass123"
        }
    }
    resp_dup_email = requests.post(f"{BASE_URL}/users", json=payload_dup_email)

    # The responses are stored in variables; no assertions are performed per the
    # empty `planned_assertions` list.
    # (Optionally, you could log or inspect them during debugging.)
    _ = (resp_unique, resp_dup_username, resp_dup_email)
