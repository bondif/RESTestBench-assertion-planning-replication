import requests
import uuid
import pytest

BASE_URL = "http://localhost:8000"


def test_registered_user_can_delete_own_account():
    # Generate unique email to avoid conflicts
    unique_id = str(uuid.uuid4())
    email = f"test_{unique_id}@example.com"
    password = "testpass123"
    full_name = "Test User"

    # Step 1: Register a new user
    register_url = f"{BASE_URL}/api/v1/users/signup"
    register_payload = {
        "email": email,
        "password": password,
        "full_name": full_name
    }
    register_response = requests.post(register_url, json=register_payload)
    assert register_response.status_code == 200, f"Registration failed: {register_response.text}"

    # Step 2: Login to get access token
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_data = {
        "username": email,
        "password": password
    }
    login_response = requests.post(login_url, data=login_data)
    assert login_response.status_code == 200, f"Login failed: {login_response.text}"
    
    token_data = login_response.json()
    access_token = token_data.get("access_token")
    assert access_token is not None, "Access token not found in login response"

    headers = {
        "Authorization": f"Bearer {access_token}"
    }

    # Step 3: Verify user can access their own profile before deletion
    me_url = f"{BASE_URL}/api/v1/users/me"
    pre_delete_response = requests.get(me_url, headers=headers)
    assert pre_delete_response.status_code == 200, f"Failed to get user profile before deletion: {pre_delete_response.text}"

    # Step 4: Delete the user's own account
    delete_response = requests.delete(me_url, headers=headers)
    
    # Assertion 1: Response status code is 200
    assert delete_response.status_code == 200, f"Account deletion failed with status {delete_response.status_code}: {delete_response.text}"

    # Assertion 2: Response body contains a 'message' field
    delete_body = delete_response.json()
    assert "message" in delete_body, f"Response body does not contain 'message' field: {delete_body}"

    # Assertion 3: After deletion, the access token is no longer valid
    post_delete_response = requests.get(me_url, headers=headers)
    # Typically, an invalid token results in 401 Unauthorized
    assert post_delete_response.status_code == 401, f"Token should be invalid after deletion, but got status {post_delete_response.status_code}"
