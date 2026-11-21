import requests
import pytest

def test_signup_with_too_long_password_returns_422():
    url = "http://localhost:8000/api/v1/users/signup"
    payload = {
        "email": "test48@example.com",
        "password": "a" * 129,
        "full_name": "Test User"
    }
    response = requests.post(url, json=payload)
    assert response.status_code == 422
