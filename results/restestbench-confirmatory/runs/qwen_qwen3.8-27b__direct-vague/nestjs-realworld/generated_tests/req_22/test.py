import requests
import pytest
import uuid


BASE_URL = "http://localhost:3000/api"


def test_profile_returns_correct_bio_and_image_fields():
    """
    Verify that the profile endpoint returns correct bio and image fields.
    
    Steps:
    1. Register a new user with specific bio and image values
    2. Get the profile of that user
    3. Assert that the bio and image fields in the profile match what was set during registration
    """
    # Generate unique identifiers to avoid conflicts
    unique_id = str(uuid.uuid4())[:8]
    username = f"testuser_{unique_id}"
    email = f"test_{unique_id}@example.com"
    password = "TestPassword123!"
    bio = f"Test bio for user {unique_id}"
    image = f"https://example.com/images/{unique_id}.png"
    
    # Step 1: Register a new user
    register_payload = {
        "user": {
            "username": username,
            "email": email,
            "password": password
        }
    }
    
    register_response = requests.post(f"{BASE_URL}/users", json=register_payload)
    assert register_response.status_code == 201, f"Registration failed with status {register_response.status_code}: {register_response.text}"
    
    register_data = register_response.json()
    assert "user" in register_data, "Response does not contain 'user' key"
    user_data = register_data["user"]
    
    # Verify the user was created with expected fields
    assert user_data["username"] == username
    assert user_data["email"] == email
    assert "token" in user_data
    token = user_data["token"]
    
    # Step 2: Update the user's bio and image
    update_payload = {
        "user": {
            "bio": bio,
            "image": image
        }
    }
    
    update_headers = {
        "Authorization": f"Token {token}"
    }
    
    update_response = requests.put(f"{BASE_URL}/user", json=update_payload, headers=update_headers)
    assert update_response.status_code == 200, f"Update user failed with status {update_response.status_code}: {update_response.text}"
    
    # Step 3: Get the profile of the user
    profile_response = requests.get(f"{BASE_URL}/profiles/{username}")
    assert profile_response.status_code == 200, f"Get profile failed with status {profile_response.status_code}: {profile_response.text}"
    
    profile_data = profile_response.json()
    assert "profile" in profile_data, "Response does not contain 'profile' key"
    profile = profile_data["profile"]
    
    # Step 4: Assert that the profile contains the correct bio and image fields
    assert "username" in profile, "Profile does not contain 'username' field"
    assert "bio" in profile, "Profile does not contain 'bio' field"
    assert "image" in profile, "Profile does not contain 'image' field"
    assert "following" in profile, "Profile does not contain 'following' field"
    
    # Verify the bio matches what we set
    assert profile["bio"] == bio, f"Bio mismatch: expected '{bio}', got '{profile['bio']}'"
    
    # Verify the image matches what we set
    assert profile["image"] == image, f"Image mismatch: expected '{image}', got '{profile['image']}'"
    
    # Verify the username matches
    assert profile["username"] == username, f"Username mismatch: expected '{username}', got '{profile['username']}'"
    
    # Verify following is a boolean
    assert isinstance(profile["following"], bool), "Following field is not a boolean"
    
    # Verify bio is a string
    assert isinstance(profile["bio"], str), "Bio field is not a string"
    
    # Verify image is a string
    assert isinstance(profile["image"], str), "Image field is not a string"
