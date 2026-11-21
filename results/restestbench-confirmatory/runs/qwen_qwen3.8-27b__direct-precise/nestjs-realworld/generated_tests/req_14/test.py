import pytest
import requests


def test_update_user_bio_and_image():
    base_url = "http://localhost:3000/api"
    
    # Step 1: Create a user with username 'updateuser1', email 'updateuser1@test.com', password 'pass123'
    register_payload = {
        "user": {
            "username": "updateuser1",
            "email": "updateuser1@test.com",
            "password": "pass123"
        }
    }
    
    register_response = requests.post(f"{base_url}/users", json=register_payload)
    
    # If user already exists, try to login instead
    if register_response.status_code == 422:
        login_payload = {
            "user": {
                "email": "updateuser1@test.com",
                "password": "pass123"
            }
        }
        login_response = requests.post(f"{base_url}/users/login", json=login_payload)
        assert login_response.status_code in [200, 201], f"Login failed with status {login_response.status_code}: {login_response.text}"
        user_data = login_response.json()["user"]
    else:
        assert register_response.status_code == 201, f"Registration failed with status {register_response.status_code}: {register_response.text}"
        user_data = register_response.json()["user"]
    
    # Extract the token
    token = user_data["token"]
    assert token is not None, "Token should not be None"
    
    # Step 2: PUT /api/user with body {"user": {"bio": "Updated bio text", "image": "https://example.com/newimage.jpg"}}
    update_payload = {
        "user": {
            "bio": "Updated bio text",
            "image": "https://example.com/newimage.jpg"
        }
    }
    
    headers = {
        "Authorization": f"Token {token}",
        "Content-Type": "application/json"
    }
    
    update_response = requests.put(f"{base_url}/user", json=update_payload, headers=headers)
    
    # Step 3: Verify response status is 200
    assert update_response.status_code == 200, f"Update user failed with status {update_response.status_code}: {update_response.text}"
    
    # Step 4: Verify response contains updated bio 'Updated bio text' and image 'https://example.com/newimage.jpg'
    update_data = update_response.json()
    
    # The PUT /user endpoint returns UnwrappedUserResponse (user object directly, not wrapped)
    assert "bio" in update_data, f"Response should contain 'bio' field. Got: {update_data}"
    assert "image" in update_data, f"Response should contain 'image' field. Got: {update_data}"
    
    assert update_data["bio"] == "Updated bio text", f"Expected bio 'Updated bio text', got '{update_data['bio']}'"
    assert update_data["image"] == "https://example.com/newimage.jpg", f"Expected image 'https://example.com/newimage.jpg', got '{update_data['image']}'"
    
    # Step 5: GET /api/user with the token
    get_response = requests.get(f"{base_url}/user", headers=headers)
    
    # Step 6: Verify the updated bio and image persisted
    assert get_response.status_code == 200, f"Get user failed with status {get_response.status_code}: {get_response.text}"
    
    get_data = get_response.json()
    
    # GET /user returns UserResponse (wrapped in "user" key)
    assert "user" in get_data, f"Response should contain 'user' key. Got: {get_data}"
    user_info = get_data["user"]
    
    assert "bio" in user_info, f"User info should contain 'bio' field. Got: {user_info}"
    assert "image" in user_info, f"User info should contain 'image' field. Got: {user_info}"
    
    assert user_info["bio"] == "Updated bio text", f"Expected persisted bio 'Updated bio text', got '{user_info['bio']}'"
    assert user_info["image"] == "https://example.com/newimage.jpg", f"Expected persisted image 'https://example.com/newimage.jpg', got '{user_info['image']}'"
