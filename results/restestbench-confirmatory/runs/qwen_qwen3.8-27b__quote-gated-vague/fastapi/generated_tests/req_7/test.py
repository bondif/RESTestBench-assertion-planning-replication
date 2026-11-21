import uuid
import requests
import pytest

BASE_URL = "http://localhost:8000"


def test_update_non_existing_item_fails_with_not_found():
    # First, we need to get an access token to authenticate the request.
    # We'll use a dummy user for this test setup, assuming the service allows login or we can create a user.
    # However, the requirement is specifically about updating a non-existing item.
    # The API requires authentication for the update endpoint.
    # Let's assume we can get a token. If not, the test will fail at the auth step, which is a precondition.
    # For the sake of a self-contained test that focuses on the "item not found" logic,
    # we will attempt to login. If login fails, the test cannot proceed to the main assertion.
    # But typically in these generated tests, we assume a valid user exists or we create one.
    # Let's try to login with a standard test user. If that fails, we might need to register.
    # Let's register a user first to ensure we have valid credentials.
    
    email = f"test_{uuid.uuid4().hex[:8]}@example.com"
    password = "testpass123"
    
    # Register user
    reg_resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json={
            "email": email,
            "password": password,
            "full_name": "Test User"
        }
    )
    assert reg_resp.status_code == 200, f"Failed to register user: {reg_resp.text}"
    
    # Login to get token
    login_resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={
            "username": email,
            "password": password
        }
    )
    assert login_resp.status_code == 200, f"Failed to login: {login_resp.text}"
    token = login_resp.json()["access_token"]
    
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    
    # Generate a random UUID that is highly unlikely to exist
    non_existing_id = str(uuid.uuid4())
    
    # Attempt to update the non-existing item
    update_resp = requests.put(
        f"{BASE_URL}/api/v1/items/{non_existing_id}",
        headers=headers,
        json={
            "title": "Updated Title",
            "description": "Updated Description"
        }
    )
    
    # Assertion 1: Updating a non-existing item results in a failure.
    # The API should return an error status code (404 is standard for Not Found).
    assert update_resp.status_code == 404, f"Expected 404 status code, but got {update_resp.status_code}: {update_resp.text}"
    
    # Assertion 2: The failure is indicated by an item-not-found error.
    # We check the response body for a message indicating the item was not found.
    # FastAPI typically returns {"detail": "Item not found"} or similar.
    response_json = update_resp.json()
    detail = response_json.get("detail", "")
    assert "not found" in detail.lower(), f"Expected 'not found' in detail, but got: {detail}"
