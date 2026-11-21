import pytest
import requests


def test_login_returns_valid_access_token():
    url = "http://localhost:8000/api/v1/login/access-token"
    data = {
        "grant_type": "password",
        "username": "admin@example.com",
        "password": "password123",
    }
    response = requests.post(url, data=data)

    # Assert login request succeeds
    assert response.status_code == 200

    # Assert response contains a valid access token
    body = response.json()
    assert "access_token" in body
    assert isinstance(body["access_token"], str)
    assert len(body["access_token"]) > 0
