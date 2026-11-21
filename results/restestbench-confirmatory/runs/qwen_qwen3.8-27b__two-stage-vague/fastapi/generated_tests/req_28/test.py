import pytest
import requests
import uuid
import random
import string

BASE_URL = "http://localhost:8000"


def generate_random_email():
    random_str = ''.join(random.choices(string.ascii_lowercase + string.digits, k=10))
    return f"user_{random_str}@example.com"


def test_superuser_creates_users_and_retrieves_all():
    # 1. Login as superuser
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_data = {
        "username": "admin@example.com",
        "password": "password123"
    }
    login_response = requests.post(login_url, data=login_data)
    
    # Assertion: The login request for the superuser (admin@example.com / password123) returns a 200 status code.
    assert login_response.status_code == 200
    
    # Assertion: The login response contains a valid access token.
    token_data = login_response.json()
    assert "access_token" in token_data
    access_token = token_data["access_token"]
    assert access_token is not None and len(access_token) > 0
    
    headers = {
        "Authorization": f"Bearer {access_token}"
    }
    
    # 2. Create first random user
    create_user_url = f"{BASE_URL}/api/v1/users/"
    email1 = generate_random_email()
    user1_data = {
        "email": email1,
        "password": "password123",
        "full_name": "Test User 1"
    }
    create_user1_response = requests.post(create_user_url, json=user1_data, headers=headers)
    
    # Assertion: The first user creation request returns a 200 status code.
    assert create_user1_response.status_code == 200
    
    # Assertion: The first created user response contains a valid email and id.
    user1_data_response = create_user1_response.json()
    assert "email" in user1_data_response
    assert "id" in user1_data_response
    assert user1_data_response["email"] == email1
    assert user1_data_response["id"] is not None
    
    # 3. Create second random user
    email2 = generate_random_email()
    user2_data = {
        "email": email2,
        "password": "password123",
        "full_name": "Test User 2"
    }
    create_user2_response = requests.post(create_user_url, json=user2_data, headers=headers)
    
    # Assertion: The second user creation request returns a 200 status code.
    assert create_user2_response.status_code == 200
    
    # Assertion: The second created user response contains a valid email and id.
    user2_data_response = create_user2_response.json()
    assert "email" in user2_data_response
    assert "id" in user2_data_response
    assert user2_data_response["email"] == email2
    assert user2_data_response["id"] is not None
    
    # 4. Retrieve all users
    get_users_url = f"{BASE_URL}/api/v1/users/"
    get_users_response = requests.get(get_users_url, headers=headers)
    
    # Assertion: The retrieve all users request returns a 200 status code.
    assert get_users_response.status_code == 200
    
    users_data = get_users_response.json()
    
    # Assertion: The retrieve all users response contains a 'data' array and a 'count' integer.
    assert "data" in users_data
    assert "count" in users_data
    assert isinstance(users_data["data"], list)
    assert isinstance(users_data["count"], int)
    
    # Assertion: The 'count' in the retrieve all users response matches the length of the 'data' array.
    assert users_data["count"] == len(users_data["data"])
    
    # Assertion: The 'data' array in the retrieve all users response includes the first created user.
    # Assertion: The 'data' array in the retrieve all users response includes the second created user.
    user_ids_in_response = [user["id"] for user in users_data["data"]]
    assert user1_data_response["id"] in user_ids_in_response
    assert user2_data_response["id"] in user_ids_in_response
