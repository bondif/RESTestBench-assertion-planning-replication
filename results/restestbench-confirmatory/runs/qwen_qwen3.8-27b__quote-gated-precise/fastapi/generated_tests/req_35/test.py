import pytest
import requests
import uuid


def test_register_user_with_existing_superuser_email():
    base_url = "http://localhost:8000"
    url = f"{base_url}/api/v1/users/signup"

    random_password = f"pass{uuid.uuid4().hex[:8]}"
    random_full_name = f"User{uuid.uuid4().hex[:8]}"

    payload = {
        "email": "admin@example.com",
        "password": random_password,
        "full_name": random_full_name
    }

    response = requests.post(url, json=payload)

    assert response.status_code == 400
    assert response.json()["detail"] == "The user with this email already exists in the system"
