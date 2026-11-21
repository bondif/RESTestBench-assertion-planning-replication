import pytest
import requests
import uuid

BASE_URL = "http://localhost:8000"


def test_login_and_read_non_existent_item():
    # Step 1: Log in and obtain an access token
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_data = {
        "grant_type": "password",
        "username": "admin@example.com",
        "password": "admin12345"
    }
    login_response = requests.post(login_url, data=login_data)
    
    # Assertion 1: Login returns 200 and contains access_token
    assert login_response.status_code == 200
    login_json = login_response.json()
    assert "access_token" in login_json
    access_token = login_json["access_token"]

    # Step 2: Attempt to read a non-existent item
    non_existent_id = str(uuid.uuid4())
    item_url = f"{BASE_URL}/api/v1/items/{non_existent_id}"
    headers = {
        "Authorization": f"Bearer {access_token}"
    }
    item_response = requests.get(item_url, headers=headers)
    
    # Assertion 2: Reading non-existent item returns 404
    assert item_response.status_code == 404
