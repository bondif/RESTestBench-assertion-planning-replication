import pytest
import requests


def test_signup_invalid_email_returns_422():
    url = "http://localhost:8000/api/v1/users/signup"
    payload = {
        "email": "not-an-email",
        "password": "validpass123",
        "full_name": "Test User"
    }
    response = requests.post(url, json=payload)
    assert response.status_code == 422
