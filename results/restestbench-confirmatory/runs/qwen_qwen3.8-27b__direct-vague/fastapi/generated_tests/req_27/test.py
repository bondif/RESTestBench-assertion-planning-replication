import pytest
import requests
import uuid
import time

BASE_URL = "http://localhost:8000"


def test_normal_user_cannot_create_another_user():
    """
    Verify that a normal (non-superuser) user cannot create another user
    via the POST /api/v1/users/ endpoint.
    """
    # Step 1: Create a normal user via the public signup endpoint
    normal_user_email = f"normal_user_{uuid.uuid4().hex[:8]}@test.com"
    normal_user_password = "Str0ngPass123!"
    normal_user_full_name = "Normal User"

    signup_payload = {
        "email": normal_user_email,
        "password": normal_user_password,
        "full_name": normal_user_full_name
    }

    signup_response = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json=signup_payload
    )
    assert signup_response.status_code == 200, f"Signup failed: {signup_response.text}"
    signup_data = signup_response.json()
    assert "id" in signup_data, "Signup response missing 'id'"
    assert "email" in signup_data, "Signup response missing 'email'"
    assert signup_data["email"] == normal_user_email

    # Step 2: Login as the normal user to get an access token
    login_payload = {
        "username": normal_user_email,
        "password": normal_user_password
    }

    login_response = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data=login_payload
    )
    assert login_response.status_code == 200, f"Login failed: {login_response.text}"
    login_data = login_response.json()
    assert "access_token" in login_data, "Login response missing 'access_token'"
    access_token = login_data["access_token"]

    # Step 3: Attempt to create another user using the normal user's token
    new_user_email = f"new_user_{uuid.uuid4().hex[:8]}@test.com"
    new_user_password = "An0therPass456!"
    new_user_full_name = "New User"

    create_user_payload = {
        "email": new_user_email,
        "password": new_user_password,
        "full_name": new_user_full_name,
        "is_active": True,
        "is_superuser": False
    }

    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }

    create_response = requests.post(
        f"{BASE_URL}/api/v1/users/",
        json=create_user_payload,
        headers=headers
    )

    # A normal user should NOT be able to create another user.
    # Expected: 403 Forbidden (or 401 Unauthorized, but 403 is more typical for permission denied)
    assert create_response.status_code in [401, 403], (
        f"Expected 401 or 403 for normal user creating another user, "
        f"but got {create_response.status_code}: {create_response.text}"
    )

    # If 403, verify the response indicates a permission error
    if create_response.status_code == 403:
        # The response body may contain a detail message
        try:
            resp_json = create_response.json()
            # Typically FastAPI returns {"detail": "..."} for HTTPException
            assert "detail" in resp_json, "403 response missing 'detail' field"
        except ValueError:
            # If response is not JSON, that's acceptable for some implementations
            pass

    # Verify that the new user was NOT actually created
    # We can check by trying to login with the new user's credentials
    verify_login_payload = {
        "username": new_user_email,
        "password": new_user_password
    }

    verify_login_response = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data=verify_login_payload
    )

    # The new user should NOT exist, so login should fail
    assert verify_login_response.status_code in [400, 401, 422], (
        f"New user should not exist, but login attempt returned "
        f"{verify_login_response.status_code}: {verify_login_response.text}"
    )
