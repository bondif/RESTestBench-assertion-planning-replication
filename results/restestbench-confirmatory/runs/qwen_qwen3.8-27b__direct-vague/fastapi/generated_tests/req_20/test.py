import pytest
import requests


def test_superuser_retrieves_own_profile():
    """
    Test that a superuser ('admin@example.com' / 'password123') can retrieve
    its own profile and confirm it is the active superuser with the configured email.
    """
    base_url = "http://localhost:8000"
    
    # Step 1: Login to get access token
    login_url = f"{base_url}/api/v1/login/access-token"
    login_data = {
        "username": "admin@example.com",
        "password": "password123"
    }
    
    login_response = requests.post(login_url, data=login_data)
    
    # Verify login was successful
    assert login_response.status_code == 200, f"Login failed with status {login_response.status_code}: {login_response.text}"
    
    # Extract access token
    token_data = login_response.json()
    assert "access_token" in token_data, "Access token not found in login response"
    access_token = token_data["access_token"]
    assert access_token, "Access token is empty"
    
    # Step 2: Retrieve own profile using the access token
    me_url = f"{base_url}/api/v1/users/me"
    headers = {
        "Authorization": f"Bearer {access_token}"
    }
    
    me_response = requests.get(me_url, headers=headers)
    
    # Verify profile retrieval was successful
    assert me_response.status_code == 200, f"Failed to retrieve profile with status {me_response.status_code}: {me_response.text}"
    
    # Parse the response
    profile = me_response.json()
    
    # Verify the response structure matches UserPublic schema
    assert "email" in profile, "Email field missing from profile response"
    assert "id" in profile, "ID field missing from profile response"
    
    # Verify the email matches the configured superuser email
    assert profile["email"] == "admin@example.com", f"Expected email 'admin@example.com', got '{profile['email']}'"
    
    # Verify the user is a superuser
    assert "is_superuser" in profile, "is_superuser field missing from profile response"
    assert profile["is_superuser"] is True, f"Expected is_superuser to be True, got {profile['is_superuser']}"
    
    # Verify the user is active
    assert "is_active" in profile, "is_active field missing from profile response"
    assert profile["is_active"] is True, f"Expected is_active to be True, got {profile['is_active']}"
    
    # Verify the ID is a valid UUID string
    import uuid
    try:
        uuid.UUID(profile["id"])
    except ValueError:
        pytest.fail(f"ID '{profile['id']}' is not a valid UUID")
