import pytest
import requests


def test_signup_with_null_email_returns_422():
    url = "http://localhost:8000/api/v1/users/signup"
    payload = {
        "email": None,
        "password": "validpass123",
        "full_name": "Test User"
    }
    headers = {"Content-Type": "application/json"}
    
    response = requests.post(url, json=payload, headers=headers)
    
    assert response.status_code == 422
