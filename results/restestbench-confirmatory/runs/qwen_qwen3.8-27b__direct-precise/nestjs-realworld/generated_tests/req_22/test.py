import pytest
import requests


def test_profile_data_retrieval():
    base_url = "http://localhost:3000/api"
    
    # Step 1: Create user1
    create_user_payload = {
        "user": {
            "username": "profilebiouser1",
            "email": "profilebiouser1@test.com",
            "password": "pass123"
        }
    }
    
    create_response = requests.post(f"{base_url}/users", json=create_user_payload)
    assert create_response.status_code == 201, f"Expected 201, got {create_response.status_code}: {create_response.text}"
    
    user_data = create_response.json()
    assert "user" in user_data, "Response should contain 'user' key"
    user = user_data["user"]
    
    # Verify user creation
    assert user["username"] == "profilebiouser1"
    assert user["email"] == "profilebiouser1@test.com"
    assert "token" in user, "User response should contain a token"
    
    token = user["token"]
    auth_header = {"Authorization": f"Token {token}"}
    
    # Step 2: Update user1's profile with bio and image
    update_user_payload = {
        "user": {
            "bio": "This is my bio text",
            "image": "https://example.com/avatar.jpg"
        }
    }
    
    update_response = requests.put(f"{base_url}/user", json=update_user_payload, headers=auth_header)
    assert update_response.status_code == 200, f"Expected 200, got {update_response.status_code}: {update_response.text}"
    
    updated_user = update_response.json()
    assert updated_user["bio"] == "This is my bio text"
    assert updated_user["image"] == "https://example.com/avatar.jpg"
    assert updated_user["username"] == "profilebiouser1"
    
    # Step 3: GET /api/profiles/profilebiouser1
    profile_response = requests.get(f"{base_url}/profiles/profilebiouser1")
    assert profile_response.status_code == 200, f"Expected 200, got {profile_response.status_code}: {profile_response.text}"
    
    profile_data = profile_response.json()
    assert "profile" in profile_data, "Response should contain 'profile' key"
    profile = profile_data["profile"]
    
    # Verify profile contains the expected data
    assert profile["username"] == "profilebiouser1", f"Expected username 'profilebiouser1', got '{profile['username']}'"
    assert profile["bio"] == "This is my bio text", f"Expected bio 'This is my bio text', got '{profile['bio']}'"
    assert profile["image"] == "https://example.com/avatar.jpg", f"Expected image 'https://example.com/avatar.jpg', got '{profile['image']}'"
    
    # Verify profile structure
    assert "following" in profile, "Profile should contain 'following' field"
    assert isinstance(profile["following"], bool), "'following' should be a boolean"
