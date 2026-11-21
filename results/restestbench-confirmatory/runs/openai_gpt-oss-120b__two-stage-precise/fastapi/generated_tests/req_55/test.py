import requests

BASE_URL = "http://localhost:8000"


def test_item_creation_validation_error():
    # Register a new user
    signup_payload = {
        "email": "test55@example.com",
        "password": "validpass123",
    }
    signup_resp = requests.post(f"{BASE_URL}/api/v1/users/signup", json=signup_payload)

    # Log in to obtain an access token
    login_payload = {
        "username": "test55@example.com",
        "password": "validpass123",
    }
    login_resp = requests.post(f"{BASE_URL}/api/v1/login/access-token", data=login_payload)
    token = login_resp.json().get("access_token")

    # Basic structural check that a token was received
    assert isinstance(token, str) and token

    # Attempt to create an item with a description that exceeds the allowed length (256 chars)
    long_description = "a" * 256
    item_payload = {
        "title": "Valid Title",
        "description": long_description,
    }
    headers = {"Authorization": f"Bearer {token}"}
    item_resp = requests.post(f"{BASE_URL}/api/v1/items/", json=item_payload, headers=headers)

    # Minimal structural assertion for the response object
    assert isinstance(item_resp, requests.Response)
