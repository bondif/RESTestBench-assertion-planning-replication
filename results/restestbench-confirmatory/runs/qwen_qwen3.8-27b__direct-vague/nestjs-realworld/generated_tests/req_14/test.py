import pytest
import requests
import uuid
import time

BASE_URL = "http://localhost:3000/api"


def generate_unique_username():
    return f"testuser_{uuid.uuid4().hex[:8]}"


def generate_unique_email():
    return f"test_{uuid.uuid4().hex[:8]}@example.com"


def test_user_profile_update_modifies_user_data_correctly():
    """
    Test that updating a user profile correctly modifies the user data.
    
    Steps:
    1. Register a new user
    2. Verify initial user data
    3. Update user profile with new bio and image
    4. Verify the update was successful
    5. Get current user and verify the changes are persisted
    """
    # Generate unique test data
    username = generate_unique_username()
    email = generate_unique_email()
    password = "TestPassword123!"
    
    # Step 1: Register a new user
    register_payload = {
        "user": {
            "username": username,
            "email": email,
            "password": password
        }
    }
    
    response = requests.post(f"{BASE_URL}/users", json=register_payload)
    assert response.status_code == 201, f"Registration failed with status {response.status_code}: {response.text}"
    
    user_data = response.json()["user"]
    assert user_data["username"] == username
    assert user_data["email"] == email
    assert user_data["bio"] == ""
    assert user_data["image"] == ""
    
    token = user_data["token"]
    auth_headers = {"Authorization": f"Token {token}"}
    
    # Step 2: Verify initial user data via GET /user
    response = requests.get(f"{BASE_URL}/user", headers=auth_headers)
    assert response.status_code == 200, f"Get current user failed with status {response.status_code}: {response.text}"
    
    current_user = response.json()["user"]
    assert current_user["username"] == username
    assert current_user["email"] == email
    assert current_user["bio"] == ""
    assert current_user["image"] == ""
    
    # Step 3: Update user profile with new bio and image
    new_bio = "Updated bio for testing purposes"
    new_image = "https://example.com/new-profile-image.jpg"
    
    update_payload = {
        "user": {
            "bio": new_bio,
            "image": new_image
        }
    }
    
    response = requests.put(f"{BASE_URL}/user", json=update_payload, headers=auth_headers)
    assert response.status_code == 200, f"Update user failed with status {response.status_code}: {response.text}"
    
    # The PUT /user endpoint returns UnwrappedUserResponse (user object directly, not wrapped)
    updated_user = response.json()
    
    # Verify the response contains the updated fields
    assert updated_user["bio"] == new_bio, f"Bio not updated correctly. Expected: {new_bio}, Got: {updated_user.get('bio')}"
    assert updated_user["image"] == new_image, f"Image not updated correctly. Expected: {new_image}, Got: {updated_user.get('image')}"
    
    # Verify other fields remain unchanged
    assert updated_user["username"] == username
    assert updated_user["email"] == email
    
    # Step 4: Verify the changes are persisted by getting the current user again
    response = requests.get(f"{BASE_URL}/user", headers=auth_headers)
    assert response.status_code == 200, f"Get current user after update failed with status {response.status_code}: {response.text}"
    
    persisted_user = response.json()["user"]
    assert persisted_user["bio"] == new_bio, f"Bio not persisted. Expected: {new_bio}, Got: {persisted_user.get('bio')}"
    assert persisted_user["image"] == new_image, f"Image not persisted. Expected: {new_image}, Got: {persisted_user.get('image')}"
    assert persisted_user["username"] == username
    assert persisted_user["email"] == email
    
    # Step 5: Also verify via profile endpoint
    response = requests.get(f"{BASE_URL}/profiles/{username}")
    assert response.status_code == 200, f"Get profile failed with status {response.status_code}: {response.text}"
    
    profile = response.json()["profile"]
    assert profile["bio"] == new_bio, f"Profile bio not updated. Expected: {new_bio}, Got: {profile.get('bio')}"
    assert profile["image"] == new_image, f"Profile image not updated. Expected: {new_image}, Got: {profile.get('image')}"
    assert profile["username"] == username
