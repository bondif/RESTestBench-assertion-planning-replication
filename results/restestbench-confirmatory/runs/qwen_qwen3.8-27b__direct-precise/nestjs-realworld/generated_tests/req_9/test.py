import pytest
import requests


def test_user_creation_and_uniqueness():
    base_url = "http://localhost:3000/api"
    
    # Step 1: Create a user with username 'uniqueuser1', email 'unique1@test.com', password 'pass123'
    # Verify status 201
    create_user_payload = {
        "user": {
            "username": "uniqueuser1",
            "email": "unique1@test.com",
            "password": "pass123"
        }
    }
    
    response = requests.post(f"{base_url}/users", json=create_user_payload)
    assert response.status_code == 201, f"Expected status 201, got {response.status_code}"
    
    # Verify response structure
    response_data = response.json()
    assert "user" in response_data, "Response should contain 'user' key"
    user_data = response_data["user"]
    assert user_data["username"] == "uniqueuser1"
    assert user_data["email"] == "unique1@test.com"
    assert "token" in user_data
    assert "bio" in user_data
    assert "image" in user_data
    
    # Step 2: Attempt to create another user with the same username but different email
    # Verify the response status is 400
    # Verify the response contains 'Username and email must be unique'
    duplicate_username_payload = {
        "user": {
            "username": "uniqueuser1",
            "email": "different@test.com",
            "password": "pass123"
        }
    }
    
    response = requests.post(f"{base_url}/users", json=duplicate_username_payload)
    assert response.status_code == 400, f"Expected status 400, got {response.status_code}"
    
    # Check that the response contains the error message
    response_data = response.json()
    # The error message could be in different formats, let's check common patterns
    error_text = str(response_data)
    assert "Username and email must be unique" in error_text, \
        f"Expected error message 'Username and email must be unique' in response: {response_data}"
    
    # Step 3: Attempt to create another user with different username but same email
    # Verify the response status is 400
    # Verify the response contains 'Username and email must be unique'
    duplicate_email_payload = {
        "user": {
            "username": "differentuser",
            "email": "unique1@test.com",
            "password": "pass123"
        }
    }
    
    response = requests.post(f"{base_url}/users", json=duplicate_email_payload)
    assert response.status_code == 400, f"Expected status 400, got {response.status_code}"
    
    # Check that the response contains the error message
    response_data = response.json()
    error_text = str(response_data)
    assert "Username and email must be unique" in error_text, \
        f"Expected error message 'Username and email must be unique' in response: {response_data}"
