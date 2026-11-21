import pytest
import requests
import uuid


def test_superuser_create_users_and_list():
    base_url = "http://localhost:8000"
    
    # Step 1: Authenticate as superuser to obtain an access token
    login_url = f"{base_url}/api/v1/login/access-token"
    login_data = {
        "username": "admin@example.com",
        "password": "password123",
        "grant_type": "password"
    }
    
    login_response = requests.post(login_url, data=login_data)
    assert login_response.status_code == 200, f"Login failed with status {login_response.status_code}: {login_response.text}"
    
    token_data = login_response.json()
    assert "access_token" in token_data, "Access token not found in login response"
    access_token = token_data["access_token"]
    
    # Set up auth header
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }
    
    # Step 2: Create two distinct users via the public create-user API
    create_user_url = f"{base_url}/api/v1/users/"
    
    # Generate unique emails for the two users
    user1_email = f"testuser1_{uuid.uuid4().hex[:8]}@example.com"
    user2_email = f"testuser2_{uuid.uuid4().hex[:8]}@example.com"
    
    # Create user 1
    user1_payload = {
        "email": user1_email,
        "password": "password123",
        "full_name": "Test User One"
    }
    
    create_user1_response = requests.post(create_user_url, json=user1_payload, headers=headers)
    assert create_user1_response.status_code == 200, f"Failed to create user 1 with status {create_user1_response.status_code}: {create_user1_response.text}"
    
    user1_data = create_user1_response.json()
    assert "id" in user1_data, "User ID not found in user 1 creation response"
    assert "email" in user1_data, "Email not found in user 1 creation response"
    user1_id = user1_data["id"]
    user1_returned_email = user1_data["email"]
    
    # Create user 2
    user2_payload = {
        "email": user2_email,
        "password": "password123",
        "full_name": "Test User Two"
    }
    
    create_user2_response = requests.post(create_user_url, json=user2_payload, headers=headers)
    assert create_user2_response.status_code == 200, f"Failed to create user 2 with status {create_user2_response.status_code}: {create_user2_response.text}"
    
    user2_data = create_user2_response.json()
    assert "id" in user2_data, "User ID not found in user 2 creation response"
    assert "email" in user2_data, "Email not found in user 2 creation response"
    user2_id = user2_data["id"]
    user2_returned_email = user2_data["email"]
    
    # Step 3: Retrieve the list of all users using the same superuser access token
    list_users_url = f"{base_url}/api/v1/users/"
    
    list_response = requests.get(list_users_url, headers=headers)
    
    # Verify the response status is 200
    assert list_response.status_code == 200, f"Failed to list users with status {list_response.status_code}: {list_response.text}"
    
    # Verify the response JSON contains a top-level 'data' collection and a top-level 'count' key
    list_data = list_response.json()
    assert "data" in list_data, "Top-level 'data' key not found in list users response"
    assert "count" in list_data, "Top-level 'count' key not found in list users response"
    
    # Verify that 'data' is a list
    assert isinstance(list_data["data"], list), "'data' field is not a list"
    
    # Verify that 'count' is an integer
    assert isinstance(list_data["count"], int), "'count' field is not an integer"
    
    # Verify that both created users appear in the 'data' collection by checking that their emails are present
    emails_in_list = [user["email"] for user in list_data["data"] if "email" in user]
    
    assert user1_email in emails_in_list, f"User 1 email {user1_email} not found in the list of users"
    assert user2_email in emails_in_list, f"User 2 email {user2_email} not found in the list of users"
    
    # Verify that for each created user, the email in the list matches the email used during creation
    # Find user 1 in the list and verify email matches
    user1_in_list = None
    for user in list_data["data"]:
        if user.get("email") == user1_email:
            user1_in_list = user
            break
    
    assert user1_in_list is not None, "User 1 not found in the list"
    assert user1_in_list["email"] == user1_email, f"User 1 email mismatch: expected {user1_email}, got {user1_in_list['email']}"
    
    # Find user 2 in the list and verify email matches
    user2_in_list = None
    for user in list_data["data"]:
        if user.get("email") == user2_email:
            user2_in_list = user
            break
    
    assert user2_in_list is not None, "User 2 not found in the list"
    assert user2_in_list["email"] == user2_email, f"User 2 email mismatch: expected {user2_email}, got {user2_in_list['email']}"
