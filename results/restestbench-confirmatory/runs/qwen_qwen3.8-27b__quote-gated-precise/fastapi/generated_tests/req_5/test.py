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
    assert login_response.status_code == 200, f"Login failed with status {login_response.status_code}"
    token_data = login_response.json()
    assert "access_token" in token_data, "Access token not found in login response"
    access_token = token_data["access_token"]
    headers = {"Authorization": f"Bearer {access_token}"}

    # Step 2: Create two items
    items_url = f"{BASE_URL}/api/v1/items/"
    
    item1_data = {"title": "Test Item 1", "description": "First test item"}
    item1_response = requests.post(items_url, json=item1_data, headers=headers)
    assert item1_response.status_code == 200, f"Failed to create item 1 with status {item1_response.status_code}"
    item1 = item1_response.json()
    assert "id" in item1, "Item 1 ID not found in response"
    
    item2_data = {"title": "Test Item 2", "description": "Second test item"}
    item2_response = requests.post(items_url, json=item2_data, headers=headers)
    assert item2_response.status_code == 200, f"Failed to create item 2 with status {item2_response.status_code}"
    item2 = item2_response.json()
    assert "id" in item2, "Item 2 ID not found in response"

    # Step 3: Retrieve list of items
    list_response = requests.get(items_url, headers=headers)
    assert list_response.status_code == 200, f"Failed to retrieve items list with status {list_response.status_code}"
    items_data = list_response.json()
    
    # Step 4: Verify the returned data contains at least the two created items
    assert "data" in items_data, "Data field not found in items list response"
    returned_items = items_data["data"]
    
    returned_ids = [item["id"] for item in returned_items]
    assert item1["id"] in returned_ids, f"Created item 1 (id: {item1['id']}) not found in returned items"
    assert item2["id"] in returned_ids, f"Created item 2 (id: {item2['id']}) not found in returned items"
