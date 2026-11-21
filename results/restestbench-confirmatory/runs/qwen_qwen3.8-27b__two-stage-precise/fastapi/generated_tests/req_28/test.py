import pytest
import requests
import uuid

BASE_URL = "http://localhost:8000"


def test_superuser_creates_two_users_and_lists_them():
    # Step 1: Authenticate as superuser
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_data = {
        "username": "admin@example.com",
        "password": "password123",
        "grant_type": "password"
    }
    login_resp = requests.post(login_url, data=login_data)
    assert login_resp.status_code == 200, f"Login failed with status {login_resp.status_code}"
    login_json = login_resp.json()
    assert "access_token" in login_json, "Login response missing 'access_token'"
    access_token = login_json["access_token"]
    assert access_token, "Access token is empty"

    headers = {"Authorization": f"Bearer {access_token}"}

    # Step 2: Create first user
    user1_email = f"user1_{uuid.uuid4().hex[:8]}@example.com"
    user1_password = "password123"
    create_user_url = f"{BASE_URL}/api/v1/users/"
    user1_payload = {
        "email": user1_email,
        "password": user1_password
    }
    create_user1_resp = requests.post(create_user_url, json=user1_payload, headers=headers)
    assert create_user1_resp.status_code == 200, f"First user creation failed with status {create_user1_resp.status_code}"
    user1_json = create_user1_resp.json()
    assert "id" in user1_json, "First user creation response missing 'id'"
    assert "email" in user1_json, "First user creation response missing 'email'"
    assert user1_json["email"] == user1_email, f"First user email mismatch: expected {user1_email}, got {user1_json['email']}"
    user1_id = user1_json["id"]

    # Step 3: Create second user
    user2_email = f"user2_{uuid.uuid4().hex[:8]}@example.com"
    user2_password = "password123"
    user2_payload = {
        "email": user2_email,
        "password": user2_password
    }
    create_user2_resp = requests.post(create_user_url, json=user2_payload, headers=headers)
    assert create_user2_resp.status_code == 200, f"Second user creation failed with status {create_user2_resp.status_code}"
    user2_json = create_user2_resp.json()
    assert "id" in user2_json, "Second user creation response missing 'id'"
    assert "email" in user2_json, "Second user creation response missing 'email'"
    assert user2_json["email"] == user2_email, f"Second user email mismatch: expected {user2_email}, got {user2_json['email']}"
    user2_id = user2_json["id"]

    # Step 4: Retrieve list of all users
    list_users_url = f"{BASE_URL}/api/v1/users/"
    list_users_resp = requests.get(list_users_url, headers=headers)
    assert list_users_resp.status_code == 200, f"User list retrieval failed with status {list_users_resp.status_code}"
    list_users_json = list_users_resp.json()
    
    assert "data" in list_users_json, "User list response missing 'data' key"
    assert isinstance(list_users_json["data"], list), "'data' key is not a list"
    
    assert "count" in list_users_json, "User list response missing 'count' key"
    assert isinstance(list_users_json["count"], int), "'count' key is not an integer"

    data_list = list_users_json["data"]
    
    # Check that both created users appear in the data collection by email
    emails_in_list = [user["email"] for user in data_list if "email" in user]
    
    assert user1_email in emails_in_list, f"First created user email {user1_email} not found in user list"
    assert user2_email in emails_in_list, f"Second created user email {user2_email} not found in user list"

    # Verify that for each created user, the email in the list matches the email used during creation
    # This is implicitly checked by the above assertions since we are checking exact email matches.
    # However, to be explicit per the plan:
    for user in data_list:
        if user.get("email") == user1_email:
            assert user["email"] == user1_email
        if user.get("email") == user2_email:
            assert user["email"] == user2_email
