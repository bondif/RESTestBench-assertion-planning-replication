import requests
import pytest

def test_signup_with_full_name_256_chars_returns_422():
    url = "http://localhost:8000/api/v1/users/signup"
    payload = {
        "email": "test49@example.com",
        "password": "validpass123",
        "full_name": "a" * 256
    }
    response = requests.post(url, json=payload)
    assert response.status_code == 422
