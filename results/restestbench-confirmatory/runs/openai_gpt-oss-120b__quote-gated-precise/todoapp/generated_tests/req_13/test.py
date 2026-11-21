import requests

BASE_URL = "http://localhost:5000"


def test_register_and_login():
    user_payload = {
        "email": "testuser@example.com",
        "password": "SecureP@ss123"
    }

    # Register the user
    requests.post(f"{BASE_URL}/users/register", json=user_payload)

    # Log in with the same credentials
    requests.post(f"{BASE_URL}/users/login", json=user_payload)
