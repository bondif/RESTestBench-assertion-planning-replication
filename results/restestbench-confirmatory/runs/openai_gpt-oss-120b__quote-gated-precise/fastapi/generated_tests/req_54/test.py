import pytest
import requests

BASE_URL = "http://localhost:8000"


@pytest.fixture
def user_credentials():
    """Credentials for the test user."""
    return {
        "email": "test54@example.com",
        "password": "validpass123",
    }


def test_create_item_with_excessive_title(user_credentials):
    # 1. Register the user
    signup_url = f"{BASE_URL}/api/v1/users/signup"
    signup_payload = {
        "email": user_credentials["email"],
        "password": user_credentials["password"],
    }
    requests.post(signup_url, json=signup_payload)

    # 2. Log in to obtain an access token
    token_url = f"{BASE_URL}/api/v1/login/access-token"
    token_payload = {
        "username": user_credentials["email"],
        "password": user_credentials["password"],
    }
    token_response = requests.post(token_url, data=token_payload)
    access_token = token_response.json().get("access_token", "")

    # 3. Attempt to create an item with a title that exceeds the allowed length
    create_item_url = f"{BASE_URL}/api/v1/items/"
    headers = {"Authorization": f"Bearer {access_token}"}
    item_payload = {
        "title": "a" * 256,  # exactly 256 characters
        "description": "Test description",
    }
    requests.post(create_item_url, json=item_payload, headers=headers)

    # No explicit assertions are made, as the planned_assertions list is empty.
