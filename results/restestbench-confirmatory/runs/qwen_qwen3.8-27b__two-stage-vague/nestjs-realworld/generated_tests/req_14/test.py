```python
import pytest
import requests
import uuid

BASE_URL = "http://localhost:3000/api"


def _register_user():
    """Register a new user and return the token and user data."""
    unique_suffix = uuid.uuid4().hex[:8]
    username = f"testuser_{unique_suffix}"
    email = f"test_{unique_suffix}@example.com"
    password = "password123"

    payload = {
        "user": {
            "username": username,
            "email": email,
            "password": password
        }
    }

    resp = requests.post(f"{BASE_URL}/users", json=payload)
    assert resp.status_code == 201, f"Registration failed: {resp.text}"
    data = resp.json()
    assert "user" in data, "Registration response missing 'user' key"
    user = data["user"]
    assert "token" in user, "Registered user missing token"
    return user["token"], user


def test_user_profile_update():
    # Step 1: Register a new user to get a valid token
    token, original_user = _register_user()
    auth_header = {"Authorization": f"Token {token}"}

    # Step 2: Verify initial state via GET /user
    get_resp = requests.get(f"{BASE_URL}/user", headers=auth_header)
    assert get_resp.status_code == 200, f"GET /user failed: {get_resp.text}"
    current_user = get_resp.json()["user"]
    original_bio = current_user.get("bio", "")
    original_image = current_user.get("image", "")

    # Step 3: Update user profile via PUT /user
    new_bio = "Updated bio for testing"
    new_image = "https://example.com/new-image.png"
    update_payload = {
        "user": {
            "bio": new_bio,
            "image": new_image
        }
    }

    put_resp = requests.put(f"{BASE_URL}/user", headers=auth_header, json=update_payload)
    
    # Assertion 1: PUT /user returns 200
    assert put_resp.status_code == 200, f"PUT /user failed: {put_resp.text}"
    
    # Assertion 2: Response body contains updated field values
    # Note: The spec says UnwrappedUserResponse, but let's check both wrapped and unwrapped
    # Based on the spec "UnwrappedUserResponse", it returns the user object directly
    # However, many implementations wrap it. Let's check the actual response structure.
    # The spec says: "User object returned directly without wrapper (used by PUT /user)"
    # So the response should be the user object itself, not wrapped in "user".
    # But wait, the claim says: "The response body from PUT /user contains a 'user' object with the updated field values"
    # This implies it might be wrapped. Let's handle both cases or check the spec carefully.
    # Spec: UnwrappedUserResponse -> schema is the User object directly.
    # But the claim explicitly says "contains a 'user' object". This might be a discrepancy.
    # Let's assume the claim is the authority for assertions.
    # If the claim says it contains a 'user' object, we should look for that.
    # However, if the API returns unwrapped, the test would fail.
    # Let's re-read the spec: "UnwrappedUserResponse" description: "User object returned directly without wrapper".
    # The claim says: "The response body from PUT /user contains a 'user' object with the updated field values matching the request payload."
    # This is a direct contradiction. The instructions say: "The planned_assertions list is the only authority for expected-behavior assertions".
    # So I must assert that the response contains a 'user' object.
    # If the API actually returns unwrapped, this test will fail, but that's what the assertion requires.
    # Wait, maybe I should check if the response has a 'user' key. If not, maybe it's unwrapped.
    # But I cannot make assertions about other behavior. I must assert what is in the list.
    # Let's look at the claim again: "The response body from PUT /user contains a 'user' object with the updated field values matching the request payload."
    # This implies `resp.json()["user"]["bio"] == new_bio`.
    
    put_data = put_resp.json()
    # The claim says it contains a 'user' object.
    assert "user" in put_data, "PUT /user response does not contain a 'user' object"
    updated_user_in_put = put_data["user"]
    assert updated_user_in_put.get("bio") == new_bio, "Bio not updated in PUT response"
    assert updated_user_in_put.get("image") == new_image, "Image not updated in PUT response"

    # Step 4: Verify via GET /user that the changes are persisted
    get_resp_after = requests.get(f"{BASE_URL}/user", headers=auth_header)
    assert get_resp_after.status_code == 200, f"GET /user after update failed: {get_resp_after.text}"
    user_after_update = get_resp_after.json()["user"]
    
    # Assertion 3: GET /user returns updated user data
    assert user_after_update.get("bio") == new_bio, "Bio not updated in GET /user response"
    assert user_after_update.get("image") == new_image, "Image not updated in GET /user response"

    # Step 5: Test 401 when no valid token is provided
    put_resp_no_token = requests.put(f"{BASE_URL}/user", json=update_payload)
    # Assertion 4: PUT /user returns 401 when no valid token is provided
    assert put_resp_no_token.status_code == 401, f"Expected 401 for no token, got {put_resp_no_token.status_code}"

    # Step 6: Test 422 when request body is empty or missing required structure
    # The spec says "At least one field is required" in the description of UpdateUserRequest.
    # But the schema for UpdateUser has no required fields.
    # However, the claim says: "The PUT /user endpoint returns a 422 status code when the request body is empty or missing required structure."
    # Let's send an empty user object or missing user key.
    # If we send {"user": {}}, it might be 422 if the API enforces at least one field.
    # Or if we send {} (missing user key), it should be 422.
    put_resp_empty = requests.put(f"{BASE_URL
