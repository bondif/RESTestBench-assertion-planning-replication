import uuid
import requests
import pytest

BASE_URL = "http://localhost:8000"


def test_update_nonexistent_item_returns_404():
    # Generate a random UUID that is very unlikely to exist
    nonexistent_id = str(uuid.uuid4())
    
    url = f"{BASE_URL}/api/v1/items/{nonexistent_id}"
    
    # ItemUpdate schema allows null for both title and description, but we can provide valid values
    # The key is that the item ID does not exist
    payload = {
        "title": "Updated Title",
        "description": "Updated Description"
    }
    
    # We need an access token to make the request
    # First, we need to login. However, the requirement says "Do not contact the service during generation."
    # But the test itself will run against the service.
    # The prompt says: "Do not contact the service during generation." This means I shouldn't make requests *now* to figure out the test.
    # But the test code itself will make requests when it runs.
    # I need to include the login step in the test to get a valid token, assuming standard credentials or a way to get one.
    # Looking at the OpenAPI spec, there is a login endpoint.
    # Usually, in these tests, we assume a user exists or we create one.
    # However, the requirement is specifically about updating a non-existent item.
    # If I don't have a token, the request will fail with 401, not 404.
    # So I must obtain a token.
    # I will assume standard test credentials or create a user if possible.
    # Let's try to login with a common test user or create one.
    # Since I cannot know the credentials, I will attempt to register a user first if login fails, or just use a placeholder.
    # Actually, a robust test would try to login. If it fails, it might be an issue with the test environment setup.
    # But typically, these APIs have a default admin or test user.
    # Let's assume we can login with a known user or we need to create one.
    # The spec has a signup endpoint: /api/v1/users/signup
    # And a login endpoint: /api/v1/login/access-token
    
    # Step 1: Get a token
    # Try to login with a generic user. If that fails, the test might need to create a user.
    # However, creating a user requires a unique email.
    # Let's try to login first. If it fails, we might need to handle that.
    # But the prompt says "Do not contact the service during generation". It doesn't say the test can't contact it.
    # The test *must* contact it to verify the behavior.
    
    # Let's assume we can get a token. I'll write the test to attempt login.
    # If the environment has a pre-configured user, this will work.
    # If not, the test will fail at the login step, which is a setup issue, not a logic issue for the specific requirement.
    # However, to be safe, I'll try to register a new user to ensure we have a valid token.
    
    email = f"test_{uuid.uuid4().hex}@example.com"
    password = "testpass123"
    
    # Register a new user to ensure we have valid credentials
    signup_url = f"{BASE_URL}/api/v1/users/signup"
    signup_payload = {
        "email": email,
        "password": password,
        "full_name": "Test User"
    }
    
    signup_response = requests.post(signup_url, json=signup_payload)
    # If signup fails, we might still try to login with existing credentials, but let's assume signup works for a fresh test.
    # If signup returns 200, we have a user.
    
    # Now login to get the token
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_data = {
        "username": email,
        "password": password
    }
    
    login_response = requests.post(login_url, data=login_data)
    
    # If login fails, the test cannot proceed to the actual requirement check.
    # We assert that we got a token to ensure the test can run the main logic.
    assert login_response.status_code == 200, f"Failed to login: {login_response.text}"
    
    token_data = login_response.json()
    access_token = token_data.get("access_token")
    assert access_token is not None, "Access token not found in login response"
    
    headers = {
        "Authorization": f"Bearer {access_token}"
    }
    
    # Step 2: Attempt to update a non-existent item
    update_response = requests.put(url, json=payload, headers=headers)
    
    # Step 3: Assertions based on planned_assertions
    # 1. Returns a 404 status code
    assert update_response.status_code == 404, f"Expected 404, got {update_response.status_code}: {update_response.text}"
    
    # 2. Response body contains an error indicating the item was not found
    response_body = update_response.json()
    # FastAPI typically returns {"detail": "Item not found"} or similar
    detail = response_body.get("detail", "")
    assert "not found" in detail.lower() or "not found" in str(response_body).lower(), \
        f"Response body does not indicate item not found: {response_body}"
