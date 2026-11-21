import pytest
import requests
import uuid
import random
import string

BASE_URL = "http://localhost:8000"


def generate_random_email():
    random_string = ''.join(random.choices(string.ascii_lowercase + string.digits, k=10))
    return f"user_{random_string}@example.com"


def generate_random_password():
    return 'password' + ''.join(random.choices(string.digits, k=4))


def test_superuser_creates_users_and_retrieves_all():
    # 1. Authenticate as superuser
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_data = {
        "username": "admin@example.com",
        "password": "password123"
    }
    login_response = requests.post(login_url, data=login_data)
    
    # Assertion 1: The superuser can successfully authenticate using the provided credentials.
    assert login_response.status_code == 200, f"Login failed with status {login_response.status_code}: {login_response.text}"
    
    token_data = login_response.json()
    access_token = token_data.get("access_token")
    assert access_token is not None, "Access token not found in login response"
    
    headers = {
        "Authorization": f"Bearer {access_token}"
    }

    # 2. Create 2 random users
    create_user_url = f"{BASE_URL}/api/v1/users/"
    created_users = []
    
    for i in range(2):
        email = generate_random_email()
        password = generate_random_password()
        full_name = f"Random User {i}"
        
        user_data = {
            "email": email,
            "password": password,
            "full_name": full_name
        }
        
        create_response = requests.post(create_user_url, json=user_data, headers=headers)
        
        # Assertion 2: The superuser creates exactly 2 random users.
        # We verify each creation is successful.
        assert create_response.status_code == 200, f"Failed to create user {email} with status {create_response.status_code}: {create_response.text}"
        
        created_user = create_response.json()
        created_users.append(created_user)

    # 3. Retrieve all users
    get_users_url = f"{BASE_URL}/api/v1/users/"
    get_response = requests.get(get_users_url, headers=headers)
    
    # Assertion 3: The superuser retrieves all users.
    assert get_response.status_code == 200, f"Failed to retrieve users with status {get_response.status_code}: {get_response.text}"
    
    users_data = get_response.json()
    
    # Assertion 4: The response from retrieving users is verified to contain the created users.
    assert "data" in users_data, "Response does not contain 'data' field"
    assert "count" in users_data, "Response does not contain 'count' field"
    
    retrieved_emails = [user["email"] for user in users_data["data"]]
    
    for created_user in created_users:
        assert created_user["email"] in retrieved_emails, f"Created user {created_user['email']} not found in retrieved users"
        
    # Also verify count matches data length
    assert users_data["count"] == len(users_data["data"]), "Count does not match length of data"
