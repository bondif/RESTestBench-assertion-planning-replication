import pytest
import requests
import uuid
import time


def test_normal_user_cannot_delete_other_user():
    base_url = "http://localhost:8000"
    
    # Generate unique email addresses to avoid conflicts
    timestamp = int(time.time())
    user1_email = f"testuser1_{timestamp}_{uuid.uuid4().hex[:8]}@test.com"
    user2_email = f"testuser2_{timestamp}_{uuid.uuid4().hex[:8]}@test.com"
    password = "TestPass123!"
    
    # Step 1: Register first user
    signup_url = f"{base_url}/api/v1/users/signup"
    user1_data = {
        "email": user1_email,
        "password": password,
        "full_name": "Test User One"
    }
    response = requests.post(signup_url, json=user1_data)
    assert response.status_code == 200, f"Failed to register user 1: {response.text}"
    user1_response = response.json()
    assert "id" in user1_response, "User 1 response missing 'id' field"
    assert user1_response["email"] == user1_email, "User 1 email mismatch"
    
    # Step 2: Authenticate first user to get access token
    login_url = f"{base_url}/api/v1/login/access-token"
    login_data = {
        "username": user1_email,
        "password": password
    }
    response = requests.post(login_url, data=login_data)
    assert response.status_code == 200, f"Failed to login user 1: {response.text}"
    token_response = response.json()
    assert "access_token" in token_response, "Login response missing 'access_token' field"
    user1_token = token_response["access_token"]
    
    # Step 3: Register second user
    user2_data = {
        "email": user2_email,
        "password": password,
        "full_name": "Test User Two"
    }
    response = requests.post(signup_url, json=user2_data)
    assert response.status_code == 200, f"Failed to register user 2: {response.text}"
    user2_response = response.json()
    assert "id" in user2_response, "User 2 response missing 'id' field"
    assert user2_response["email"] == user2_email, "User 2 email mismatch"
    user2_id = user2_response["id"]
    
    # Step 4: Attempt to delete second user using first user's token
    delete_url = f"{base_url}/api/v1/users/{user2_id}"
    headers = {
        "Authorization": f"Bearer {user1_token}"
    }
    response = requests.delete(delete_url, headers=headers)
    
    # Verify the response status is 403
    assert response.status_code == 403, f"Expected 403 status code, got {response.status_code}: {response.text}"
    
    # Verify the response JSON contains a 'detail' field equal to the expected message
    response_json = response.json()
    assert "detail" in response_json, "Response missing 'detail' field"
    assert response_json["detail"] == "The user doesn't have enough privileges", \
        f"Expected detail 'The user doesn't have enough privileges', got '{response_json['detail']}'"
    
    # Step 5: Verify the second user still exists by logging in as that user
    login_data_user2 = {
        "username": user2_email,
        "password": password
    }
    response = requests.post(login_url, data=login_data_user2)
    assert response.status_code == 200, f"User 2 should still exist and be able to login: {response.text}"
    token_response_user2 = response.json()
    assert "access_token" in token_response_user2, "User 2 login response missing 'access_token' field"
