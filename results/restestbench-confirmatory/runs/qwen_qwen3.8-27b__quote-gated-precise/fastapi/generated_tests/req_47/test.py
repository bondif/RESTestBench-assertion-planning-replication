import pytest
import requests


def test_signup_with_short_password_returns_422():
    url = "http://localhost:8000/api/v1/users/signup"
    payload = {
        "email": "test47@example.com",
        "password": "1234567",
        "full_name": "Test User"
    }
    headers = {"Content-Type": "application/json"}

    response = requests.post(url, json=payload, headers=headers)

    # Assert the response status code is 422
    assert response.status_code == 422

    # Assert the response indicates a validation error
    assert "detail" in response.json()
    assert isinstance(response.json()["detail"], list)
    assert len(response.json()["detail"]) > 0
