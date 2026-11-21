import pytest
import requests
import uuid


BASE_URL = "http://localhost:3000/api"


def test_user_profile_update_modifies_user_data_correctly():
    # Generate unique identifiers to avoid conflicts
    unique_id = uuid.uuid4().hex[:8]
    username = f"testuser_{unique_id}"
    email = f"test_{unique_id}@example.com"
    password = "password123"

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
    original_bio = user_data["bio"]
    original_image = user_data["image"]

    # Step 2: Update the user profile
    new_bio = f"Updated bio for {unique_id}"
    new_image = f"https://example.com/image_{unique_id}.png"
    
    update_payload = {
        "user": {
            "bio": new_bio,
            "image": new_image
        }
    }
    
    headers = {
        "Authorization": f"Token {token}"
    }
    
    update_response = requests.put(f"{BASE_URL}/user", json=update_payload, headers=headers)
    assert update_response.status_code == 200, f"Update failed: {update_response.text}"
    
    updated_user = update_response.json()
    
    # Step 3: Verify the update was successful
    assert updated_user["bio"] == new_bio, f"Bio was not updated correctly. Expected: {new_bio}, Got: {updated_user['bio']}"
    assert updated_user["image"] == new_image, f"Image was not updated correctly. Expected: {new_image}, Got: {updated_user['image']}"
    
    # Step 4: Verify by fetching the current user again
    get_response = requests.get(f"{BASE_URL}/user", headers=headers)
    assert get_response.status_code == 200, f"Get user failed: {get_response.text}"
    
    fetched_user = get_response.json()["user"]
    assert fetched_user["bio"] == new_bio, f"Fetched bio does not match updated bio. Expected: {new_bio}, Got: {fetched_user['bio']}"
    assert fetched_user["image"] == new_image, f"Fetched image does not match updated image. Expected: {new_image}, Got: {fetched_user['image']}"
