import requests
import pytest

BASE_URL = "http://localhost:3000/api"


def test_update_user_bio_and_image():
    # Step 1: Create a user
    create_user_payload = {
        "user": {
            "username": "updateuser1",
            "email": "updateuser1@test.com",
            "password": "pass123"
        }
    }
    create_response = requests.post(f"{BASE_URL}/users", json=create_user_payload)
    
    # Assertion 1: POST /api/users returns 201
    assert create_response.status_code == 201, f"Expected 201, got {create_response.status_code}"
    
    # Assertion 2: Response contains a user object with a non-empty token
    create_data = create_response.json()
    assert "user" in create_data, "Response does not contain 'user' key"
    user_obj = create_data["user"]
    assert "token" in user_obj, "User object does not contain 'token' key"
    assert user_obj["token"], "Token is empty"
    
    token = user_obj["token"]
    headers = {"Authorization": f"Token {token}"}
    
    # Step 2: Update user with PUT /api/user
    update_user_payload = {
        "user": {
            "bio": "Updated bio text",
            "image": "https://example.com/newimage.jpg"
        }
    }
    update_response = requests.put(f"{BASE_URL}/user", json=update_user_payload, headers=headers)
    
    # Assertion 3: PUT /api/user returns 200
    assert update_response.status_code == 200, f"Expected 200, got {update_response.status_code}"
    
    # Assertion 4 & 5: Response contains updated bio and image
    update_data = update_response.json()
    # According to OpenAPI, PUT /user returns UnwrappedUserResponse (user object directly, not wrapped)
    # But let's check both possibilities to be safe, though the spec says unwrapped
    if "user" in update_data:
        updated_user = update_data["user"]
    else:
        updated_user = update_data
        
    assert updated_user.get("bio") == "Updated bio text", f"Expected bio 'Updated bio text', got {updated_user.get('bio')}"
    assert updated_user.get("image") == "https://example.com/newimage.jpg", f"Expected image 'https://example.com/newimage.jpg', got {updated_user.get('image')}"
    
    # Step 3: GET /api/user to verify persistence
    get_response = requests.get(f"{BASE_URL}/user", headers=headers)
    
    # Assertion 6: GET /api/user returns 200
    assert get_response.status_code == 200, f"Expected 200, got {get_response.status_code}"
    
    # Assertion 7 & 8: Response contains persisted bio and image
    get_data = get_response.json()
    # GET /user returns UserResponse (wrapped in 'user')
    assert "user" in get_data, "Response does not contain 'user' key"
    fetched_user = get_data["user"]
    
    assert fetched_user.get("bio") == "Updated bio text", f"Expected bio 'Updated bio text', got {fetched_user.get('bio')}"
    assert fetched_user.get("image") == "https://example.com/newimage.jpg", f"Expected image 'https://example.com/newimage.jpg', got {fetched_user.get('image')}"
