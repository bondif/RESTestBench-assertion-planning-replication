```python
import pytest
import requests
import uuid
import random
import string

BASE_URL = "http://localhost:8000"
ADMIN_EMAIL = "admin@example.com"
ADMIN_PASSWORD = "password123"


def generate_random_email():
    """Generate a random email address."""
    random_str = ''.join(random.choices(string.ascii_lowercase + string.digits, k=10))
    return f"user_{random_str}@test.com"


def generate_random_password():
    """Generate a random password that meets the minimum length requirement."""
    return 'password' + ''.join(random.choices(string.digits, k=4))


def get_access_token(email, password):
    """Get an access token for the given credentials."""
    url = f"{BASE_URL}/api/v1/login/access-token"
    data = {
        "username": email,
        "password": password
    }
    response = requests.post(url, data=data)
    assert response.status_code == 200, f"Login failed with status {response.status_code}: {response.text}"
    token_data = response.json()
    assert "access_token" in token_data, "Access token not found in response"
    return token_data["access_token"]


def create_user(access_token, email, password, full_name=None):
    """Create a new user using the admin access token."""
    url = f"{BASE_URL}/api/v1/users/"
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }
    user_data = {
        "email": email,
        "password": password
    }
    if full_name:
        user_data["full_name"] = full_name
    
    response = requests.post(url, headers=headers, json=user_data)
    return response


def get_all_users(access_token):
    """Retrieve all users using the admin access token."""
    url = f"{BASE_URL}/api/v1/users/"
    headers = {
        "Authorization": f"Bearer {access_token}"
    }
    response = requests.get(url, headers=headers)
    return response


def test_superuser_creates_two_random_users_and_retrieves_all():
    """
    Test that a superuser can create 2 random users and retrieve all users.
    Verify the response structure and that the created users are present.
    """
    # Step 1: Login as superuser
    access_token = get_access_token(ADMIN_EMAIL, ADMIN_PASSWORD)
    assert access_token is not None, "Failed to get access token for superuser"
    
    # Step 2: Generate 2 random users
    user1_email = generate_random_email()
    user1_password = generate_random_password()
    user1_full_name = "Test User One"
    
    user2_email = generate_random_email()
    user2_password = generate_random_password()
    user2_full_name = "Test User Two"
    
    # Step 3: Create the first user
    response1 = create_user(access_token, user1_email, user1_password, user1_full_name)
    assert response1.status_code == 200, f"Failed to create user 1: {response1.status_code} - {response1.text}"
    user1_data = response1.json()
    assert "id" in user1_data, "User 1 response missing 'id'"
    assert "email" in user1_data, "User 1 response missing 'email'"
    assert user1_data["email"] == user1_email, f"User 1 email mismatch: expected {user1_email}, got {user1_data['email']}"
    assert user1_data.get("full_name") == user1_full_name, f"User 1 full_name mismatch: expected {user1_full_name}, got {user1_data.get('full_name')}"
    assert user1_data.get("is_active") == True, "User 1 should be active by default"
    assert user1_data.get("is_superuser") == False, "User 1 should not be superuser by default"
    
    # Step 4: Create the second user
    response2 = create_user(access_token, user2_email, user2_password, user2_full_name)
    assert response2.status_code == 200, f"Failed to create user 2: {response2.status_code} - {response2.text}"
    user2_data = response2.json()
    assert "id" in user2_data, "User 2 response missing 'id'"
    assert "email" in user2_data, "User 2 response missing 'email'"
    assert user2_data["email"] == user2_email, f"User 2 email mismatch: expected {user2_email}, got {user2_data['email']}"
    assert user2_data.get("full_name") == user2_full_name, f"User 2 full_name mismatch: expected {user2_full_name}, got {user2_data.get('full_name')}"
    assert user2_data.get("is_active") == True, "User 2 should be active by default"
    assert user2_data.get("is_superuser") == False, "User 2 should not be superuser by default"
    
    # Step 5: Retrieve all users
    response_all = get_all_users(access_token)
    assert response_all.status_code == 200, f"Failed to retrieve all users: {response_all.status_code} - {response_all.text}"
    all_users_data = response_all.json()
    
    # Verify response structure
    assert "data" in all_users_data, "Response missing 'data' field"
    assert "count" in all_users_data, "Response missing 'count' field"
    assert isinstance(all_users_data["data"], list), "'data' field should be a list"
    assert isinstance(all_users_data["count"], int), "'count' field should be an integer"
    
    # Verify count matches the length of data
    assert all_users_data["count"] == len(all_users_data["data"]), f"Count mismatch: expected {len(all_users_data['data'])}, got {all_users_data['count']}"
    
    # Verify that both created users are present in the list
    emails_in_response = [user["email"] for user in all_users_data["data"]]
    assert user1_email in emails_in_response, f"User 1 email {user1_email} not found in retrieved users"
    assert user2_email in emails_in_response, f"User 2 email {user2_email} not found in retrieved users"
    
    # Verify that the superuser is also present (since we're retrieving all users)
    assert ADMIN_EMAIL in emails_in_response, f"Superuser email {ADMIN_EMAIL} not found in retrieved users"
    
    # Verify each user in the response has the required fields
