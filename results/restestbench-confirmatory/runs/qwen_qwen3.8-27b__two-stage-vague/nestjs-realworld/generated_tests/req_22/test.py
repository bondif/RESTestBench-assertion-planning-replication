import pytest
import requests
import uuid

BASE_URL = "http://localhost:3000/api"


def test_profile_returns_correct_bio_and_image_fields():
    # Generate unique identifiers to avoid conflicts
    unique_id = uuid.uuid4().hex[:8]
    username = f"testuser_{unique_id}"
    email = f"test_{unique_id}@example.com"
    password = "password123"
    bio = f"Test bio {unique_id}"
    image = f"https://example.com/image_{unique_id}.png"

    # Step 1: Register a new user
    register_payload = {
        "user": {
            "username": username,
            "email": email,
            "password": password
        }
    }
    register_response = requests.post(f"{BASE_URL}/users", json=register_payload)
    assert register_response.status_code == 201, f"Registration failed: {register_response.text}"
    
    user_data = register_response.json()["user"]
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
    assert update_response.status_code == 200, f"Update user failed: {update_response.text}"
    
    # Step 3: Get the profile
    profile_response = requests.get(f"{BASE_URL}/profiles/{username}")
    assert profile_response.status_code == 200, f"Get profile failed: {profile_response.text}"
    
    profile_data = profile_response.json()
    
    # Assertions based on planned_assertions
    # 1. The response from GET /profiles/{username} contains a 'profile' object.
    assert "profile" in profile_data, "Response does not contain 'profile' object"
    
    profile = profile_data["profile"]
    
    # 2. The 'profile' object contains a 'bio' field.
    assert "bio" in profile, "Profile object does not contain 'bio' field"
    
    # 3. The 'profile' object contains an 'image' field.
    assert "image" in profile, "Profile object does not contain 'image' field"
    
    # 4. The 'bio' field in the profile response matches the bio associated with the user.
    assert profile["bio"] == bio, f"Bio mismatch: expected {bio}, got {profile['bio']}"
    
    # 5. The 'image' field in the profile response matches the image associated with the user.
    assert profile["image"] == image, f"Image mismatch: expected {image}, got {profile['image']}"
