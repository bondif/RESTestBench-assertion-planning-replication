import pytest
import requests
import uuid

BASE_URL = "http://localhost:8000"


def test_login_and_read_nonexistent_item():
    # Log in
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_data = {
        "grant_type": "password",
        "username": "admin@example.com",
        "password": "admin12345"
    }
    login_response = requests.post(login_url, data=login_data)
    assert login_response.status_code == 200, "Login failed"
    
    token_data = login_response.json()
    access_token = token_data["access_token"]
    
    # Attempt to read a non-existent item
    item_id = str(uuid.uuid4())
    item_url = f"{BASE_URL}/api/v1/items/{item_id}"
    headers = {
        "Authorization": f"Bearer {access_token}"
    }
    item_response = requests.get(item_url, headers=headers)
    
    # Confirm a not-found response
    assert item_response.status_code == 404, f"Expected 404, got {item_response.status_code}"
