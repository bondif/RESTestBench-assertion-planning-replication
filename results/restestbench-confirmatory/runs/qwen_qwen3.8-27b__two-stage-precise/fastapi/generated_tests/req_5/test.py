import requests
import pytest

BASE_URL = "http://localhost:8000"


def test_superuser_create_and_list_items():
    # Step 1: Authenticate as superuser
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_data = {
        "username": "admin@example.com",
        "password": "password123",
        "grant_type": "password"
    }
    login_response = requests.post(login_url, data=login_data)
    
    # Assertion 1: Login returns 200
    assert login_response.status_code == 200, f"Login failed with status {login_response.status_code}"
    
    # Assertion 2: Login response contains a valid access token
    token_data = login_response.json()
    assert "access_token" in token_data, "Access token not found in login response"
    access_token = token_data["access_token"]
    assert access_token, "Access token is empty"
    
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }
    
    # Step 2: Create two items
    items_url = f"{BASE_URL}/api/v1/items/"
    
    # Create first item
    item1_data = {
        "title": "Test Item 1",
        "description": "First test item"
    }
    create_item1_response = requests.post(items_url, json=item1_data, headers=headers)
    
    # Assertion 3: First item creation returns 200
    assert create_item1_response.status_code == 200, f"First item creation failed with status {create_item1_response.status_code}"
    
    # Create second item
    item2_data = {
        "title": "Test Item 2",
        "description": "Second test item"
    }
    create_item2_response = requests.post(items_url, json=item2_data, headers=headers)
    
    # Assertion 4: Second item creation returns 200
    assert create_item2_response.status_code == 200, f"Second item creation failed with status {create_item2_response.status_code}"
    
    # Step 3: Retrieve list of items
    list_items_response = requests.get(items_url, headers=headers)
    
    # Assertion 5: Item list retrieval returns 200
    assert list_items_response.status_code == 200, f"Item list retrieval failed with status {list_items_response.status_code}"
    
    # Assertion 6: Item list response data contains at least the two items that were created
    items_data = list_items_response.json()
    assert "data" in items_data, "Data field not found in items response"
    items_list = items_data["data"]
    
    # Check that both created items are present in the list
    titles_in_list = [item["title"] for item in items_list]
    assert "Test Item 1" in titles_in_list, "First created item not found in items list"
    assert "Test Item 2" in titles_in_list, "Second created item not found in items list"
