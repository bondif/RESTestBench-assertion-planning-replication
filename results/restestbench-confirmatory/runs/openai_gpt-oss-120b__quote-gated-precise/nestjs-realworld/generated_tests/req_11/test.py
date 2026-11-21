import requests

BASE_URL = "http://localhost:3000/api"


def test_user_login_flow():
    # 1. Register a new user
    register_payload = {
        "user": {
            "username": "logintest1",
            "email": "logintest1@test.com",
            "password": "correctpass123"
        }
    }
    requests.post(f"{BASE_URL}/users", json=register_payload)

    # 2. Successful login
    login_success_payload = {
        "user": {
            "email": "logintest1@test.com",
            "password": "correctpass123"
        }
    }
    requests.post(f"{BASE_URL}/users/login", json=login_success_payload)

    # 3. Failed login with wrong password
    login_fail_payload = {
        "user": {
            "email": "logintest1@test.com",
            "password": "wrongpass456"
        }
    }
    requests.post(f"{BASE_URL}/users/login", json=login_fail_payload)
