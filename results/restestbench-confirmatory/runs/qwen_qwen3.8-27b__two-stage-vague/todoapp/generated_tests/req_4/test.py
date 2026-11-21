import pytest
import requests


def test_get_non_existent_todo_returns_404():
    """
    Test that getting a non-existent todo returns 404 Not Found.
    """
    base_url = "http://localhost:5000"
    
    # Register a user
    register_payload = {
        "email": "testuser@example.com",
        "password": "password123"
    }
    register_response = requests.post(f"{base_url}/users/register", json=register_payload)
    
    # Login to get access token
    login_payload = {
        "email": "testuser@example.com",
        "password": "password123"
    }
    login_response = requests.post(f"{base_url}/users/login", json=login_payload)
    
    # Extract access token
    if login_response.status_code == 200:
        token_data = login_response.json()
        access_token = token_data.get("accessToken")
    else:
        pytest.fail(f"Failed to login: {login_response.status_code} - {login_response.text}")
    
    # Try to get a non-existent todo (using a very large ID that's unlikely to exist)
    non_existent_id = 999999
    headers = {
        "Authorization": f"Bearer {access_token}"
    }
    
    response = requests.get(f"{base_url}/todos/{non_existent_id}", headers=headers)
    
    # Assert that the response is 404 Not Found
    assert response.status_code == 404, f"Expected 404 Not Found, but got {response.status_code}"
