import uuid

import requests

BASE_URL = "http://localhost:5000"


def test_register_user_success():
    """
    Register a user with valid credentials.
    Expected: HTTP 200 response indicating successful registration.
    """
    # Prepare a unique, valid email address and a non‑empty password
    email = f"test_{uuid.uuid4().hex}@example.com"
    password = "Password123!"

    payload = {
        "email": email,
        "password": password,
    }

    response = requests.post(f"{BASE_URL}/users/register", json=payload)

    # Planned assertion: HTTP 200 indicates successful registration
    assert response.status_code == 200
