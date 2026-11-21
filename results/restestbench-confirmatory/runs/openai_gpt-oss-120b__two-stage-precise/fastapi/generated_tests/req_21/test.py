import uuid

import requests

BASE_URL = "http://localhost:8000"


def test_user_registration_and_profile():
    # Create a unique test email address
    test_email = f"test_user_{uuid.uuid4().hex}@example.com"
    test_password = "StrongPass123!"

    # 1. Register the user
    register_resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json={
            "email": test_email,
            "password": test_password,
        },
    )
    register_resp.raise_for_status()

    # 2. Obtain an access token via login
    token_resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={
            "username": test_email,
            "password": test_password,
        },
    )
    token_resp.raise_for_status()
    token_data = token_resp.json()
    access_token = token_data["access_token"]

    # 3. Retrieve the authenticated user's profile
    profile_resp = requests.get(
        f"{BASE_URL}/api/v1/users/me",
        headers={"Authorization": f"Bearer {access_token}"},
    )
    profile_resp.raise_for_status()
    # Access the JSON to ensure the body is present and parsable
    _profile_json = profile_resp.json()
