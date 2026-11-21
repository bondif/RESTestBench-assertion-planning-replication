import pytest
import requests
import uuid


def test_update_user_email_conflict():
    base_url = "http://localhost:8000"
    
    # Generate unique emails and passwords for the two test users
    unique_suffix = str(uuid.uuid4())[:8]
    user1_email = f"testuser1_{unique_suffix}@example.com"
    user2_email = f"testuser2_{unique_suffix}@example.com"
    user1_password = "password123"
    user2_password = "password456"
    
    # Step 1: Register the first user via public signup
    signup_url = f"{base_url}/api/v1/users/signup"
    signup_payload_1 = {
        "email": user1_email,
        "password": user1_password,
        "full_name": "Test User One"
    }
    response1 = requests.post(signup_url, json=signup_payload_1)
    assert response1.status_code == 200, f"Expected 200 for first user signup, got {response1.status_code}: {response1.text}"
    user1_data = response1.json()
    user1_id = user1_data["id"]
    assert user1_data["email"] == user1_email
    
    # Step 2: Register the second user via public signup
    signup_payload_2 = {
        "email": user2_email,
        "password": user2_password,
        "full_name": "Test User Two"
    }
    response2 = requests.post(signup_url, json=signup_payload_2)
    assert response2.status_code == 200, f"Expected 200 for second user signup, got {response2.status_code}: {response2.text}"
    user2_data = response2.json()
    user2_id = user2_data["id"]
    assert user2_data["email"] == user2_email
    
    # Step 3: Authenticate as superuser to obtain access token
    login_url = f"{base_url}/api/v1/login/access-token"
    login_data = {
        "username": "admin@example.com",
        "password": "password123"
    }
    login_response = requests.post(login_url, data=login_data)
    assert login_response.status_code == 200, f"Expected 200 for superuser login, got {login_response.status_code}: {login_response.text}"
    token_data = login_response.json()
    access_token = token_data["access_token"]
    assert access_token is not None and len(access_token) > 0
    
    # Step 4: Attempt to update the first user's email to the second user's email
    update_url = f"{base_url}/api/v1/users/{user1_id}"
    update_payload = {
        "email": user2_email
    }
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }
    update_response = requests.patch(update_url, json=update_payload, headers=headers)
    
    # Step 5: Verify the response status is 409
    assert update_response.status_code == 409, f"Expected 409 for email conflict, got {update_response.status_code}: {update_response.text}"
    
    # Step 6: Verify the response body contains a "detail" field equal to "User with this email already exists"
    response_body = update_response.json()
    assert "detail" in response_body, f"Response body missing 'detail' field: {response_body}"
    assert response_body["detail"] == "User with this email already exists", f"Expected detail to be 'User with this email already exists', got: {response_body['detail']}"
