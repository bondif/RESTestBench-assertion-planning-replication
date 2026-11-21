import pytest
import requests

BASE_URL = "http://localhost:8000"


@pytest.fixture(scope="module")
def user_credentials():
    """Credentials for the test user."""
    return {
        "email": "test63@example.com",
        "password": "validpass123",
    }


def test_register_login_and_create_item_validation_error(user_credentials):
    # 1. Register a new user
    signup_resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json={
            "email": user_credentials["email"],
            "password": user_credentials["password"],
        },
    )
    assert signup_resp.status_code == 200, "User registration should succeed with 200"
    signup_json = signup_resp.json()
    # Verify response resembles a UserPublic object (has at least email and id)
    assert "email" in signup_json and signup_json["email"] == user_credentials["email"]
    assert "id" in signup_json

    # 2. Log in to obtain an access token
    token_resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={
            "username": user_credentials["email"],
            "password": user_credentials["password"],
        },
    )
    assert token_resp.status_code == 200, "Login should succeed with 200"
    token_json = token_resp.json()
    # Verify Token contains an access_token
    assert "access_token" in token_json
    access_token = token_json["access_token"]

    # 3. Attempt to create an item with a null title
    headers = {"Authorization": f"Bearer {access_token}"}
    item_resp = requests.post(
        f"{BASE_URL}/api/v1/items/",
        json={"title": None, "description": "Test description"},
        headers=headers,
    )
    # Expect a validation error because title is required and cannot be null
    assert item_resp.status_code == 422, "Creating item with null title should return 422"
