import pytest
import requests


def test_signup_with_null_password_returns_422():
    url = "http://localhost:8000/api/v1/users/signup"
    payload = {
        "email": "test62@example.com",
        "password": None,
        "full_name": "Test User"
    }
    response = requests.post(url, json=payload)
    assert response.status_code == 422
