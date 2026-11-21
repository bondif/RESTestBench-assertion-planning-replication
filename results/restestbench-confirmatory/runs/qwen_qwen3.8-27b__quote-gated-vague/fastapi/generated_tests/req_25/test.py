import pytest
import requests
import uuid


BASE_URL = "http://localhost:8000"


def test_registered_user_cannot_retrieve_another_user_by_id():
    # Create a new user (registered user)
    email = f"test_user_{uuid.uuid4().hex[:8]}@example.com"
    password = "testpass123"
    full_name = "Test User"

    signup_response = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json={
            "email": email,
            "password": password,
            "full_name": full_name
        }
    )
    assert signup_response.status_code == 200, f"Signup failed: {signup_response.text}"
    user_data = signup_response.json()
    user_id = user_data["id"]

    # Login as the registered user
    login_response = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={
            "username": email,
            "password": password
        }
    )
    assert login_response.status_code == 200, f"Login failed: {login_response.text}"
    token_data = login_response.json()
    access_token = token_data["access_token"]

    # Create another user to attempt retrieval
    other_email = f"other_user_{uuid.uuid4().hex[:8]}@example.com"
    other_password = "testpass123"
    other_full_name = "Other User"

    other_signup_response = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json={
            "email": other_email,
            "password": other_password,
            "full_name": other_full_name
        }
    )
    assert other_signup_response.status_code == 200, f"Other user signup failed: {other_signup_response.text}"
    other_user_data = other_signup_response.json()
    other_user_id = other_user_data["id"]

    # Attempt to retrieve the other user by id using the registered user's token
    headers = {
        "Authorization": f"Bearer {access_token}"
    }
    retrieve_response = requests.get(
        f"{BASE_URL}/api/v1/users/{other_user_id}",
        headers=headers
    )

    # Assert that the registered user cannot retrieve another user by id
    assert retrieve_response.status_code != 200, "Registered user was able to retrieve another user by id"
