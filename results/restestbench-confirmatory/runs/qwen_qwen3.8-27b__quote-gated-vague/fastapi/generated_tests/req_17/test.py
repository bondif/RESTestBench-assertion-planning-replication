import requests
import uuid
import pytest

BASE_URL = "http://localhost:8000"
SUPERUSER_EMAIL = "admin@example.com"
SUPERUSER_PASSWORD = "password123"


def test_password_recovery_flow_for_new_user():
    # Step 1: Login as superuser to get access token
    login_response = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={
            "grant_type": "password",
            "username": SUPERUSER_EMAIL,
            "password": SUPERUSER_PASSWORD,
        },
    )
    assert login_response.status_code == 200, f"Superuser login failed: {login_response.text}"
    token_data = login_response.json()
    access_token = token_data["access_token"]
    headers = {"Authorization": f"Bearer {access_token}"}

    # Step 2: Create a new user
    new_user_email = f"test_user_{uuid.uuid4().hex[:8]}@example.com"
    new_user_password = "password123"
    create_user_response = requests.post(
        f"{BASE_URL}/api/v1/users/",
        json={
            "email": new_user_email,
            "password": new_user_password,
            "full_name": "Test User",
        },
        headers=headers,
    )
    assert create_user_response.status_code == 200, f"User creation failed: {create_user_response.text}"
    user_data = create_user_response.json()
    assert user_data["email"] == new_user_email

    # Step 3: Initiate password recovery for the new user
    recovery_response = requests.post(
        f"{BASE_URL}/api/v1/password-recovery/{new_user_email}"
    )
    assert recovery_response.status_code == 200, f"Password recovery initiation failed: {recovery_response.text}"
    recovery_data = recovery_response.json()
    assert "message" in recovery_data

    # Step 4: Verify the user can still login with the original password (since we haven't reset it yet)
    login_new_user_response = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={
            "grant_type": "password",
            "username": new_user_email,
            "password": new_user_password,
        },
    )
    assert login_new_user_response.status_code == 200, f"New user login failed: {login_new_user_response.text}"
    new_user_token = login_new_user_response.json()["access_token"]
    new_user_headers = {"Authorization": f"Bearer {new_user_token}"}

    # Step 5: Verify the new user can access their profile
    me_response = requests.get(
        f"{BASE_URL}/api/v1/users/me",
        headers=new_user_headers,
    )
    assert me_response.status_code == 200, f"Get user me failed: {me_response.text}"
    me_data = me_response.json()
    assert me_data["email"] == new_user_email

    # Step 6: Cleanup - delete the new user
    delete_user_response = requests.delete(
        f"{BASE_URL}/api/v1/users/me",
        headers=new_user_headers,
    )
    assert delete_user_response.status_code == 200, f"User deletion failed: {delete_user_response.text}"
