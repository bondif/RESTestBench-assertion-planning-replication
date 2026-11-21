import uuid
import requests
import pytest

BASE_URL = "http://localhost:8000"


def test_create_and_retrieve_item_as_superuser():
    # Step 1: Authenticate as superuser
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_payload = {
        "username": "admin@example.com",
        "password": "password123",
        "grant_type": "password"
    }
    login_resp = requests.post(login_url, data=login_payload)
    assert login_resp.status_code == 200, f"Login failed with status {login_resp.status_code}: {login_resp.text}"
    
    login_data = login_resp.json()
    assert "access_token" in login_data, "Login response missing 'access_token'"
    assert login_data["access_token"], "Login response 'access_token' is empty"
    
    access_token = login_data["access_token"]
    headers = {"Authorization": f"Bearer {access_token}"}

    # Step 2: Create a new item
    create_item_url = f"{BASE_URL}/api/v1/items/"
    item_payload = {
        "title": "Test Item Title",
        "description": "Test Item Description"
    }
    create_resp = requests.post(create_item_url, json=item_payload, headers=headers)
    assert create_resp.status_code == 200, f"Item creation failed with status {create_resp.status_code}: {create_resp.text}"
    
    created_item = create_resp.json()
    
    # Validate created item fields
    assert "id" in created_item, "Created item missing 'id'"
    assert "owner_id" in created_item, "Created item missing 'owner_id'"
    assert "title" in created_item, "Created item missing 'title'"
    assert "description" in created_item, "Created item missing 'description'"
    
    # Check UUID validity
    try:
        uuid.UUID(created_item["id"])
    except ValueError:
        pytest.fail(f"Created item 'id' is not a valid UUID: {created_item['id']}")
        
    try:
        uuid.UUID(created_item["owner_id"])
    except ValueError:
        pytest.fail(f"Created item 'owner_id' is not a valid UUID: {created_item['owner_id']}")
        
    # Check exact matches for creation response
    assert created_item["title"] == item_payload["title"], f"Created item title mismatch: {created_item['title']} != {item_payload['title']}"
    assert created_item["description"] == item_payload["description"], f"Created item description mismatch: {created_item['description']} != {item_payload['description']}"

    # Step 3: Retrieve the item by ID
    item_id = created_item["id"]
    retrieve_item_url = f"{BASE_URL}/api/v1/items/{item_id}"
    retrieve_resp = requests.get(retrieve_item_url, headers=headers)
    assert retrieve_resp.status_code == 200, f"Item retrieval failed with status {retrieve_resp.status_code}: {retrieve_resp.text}"
    
    retrieved_item = retrieve_resp.json()
    
    # Check exact matches for retrieved item
    assert retrieved_item["title"] == created_item["title"], f"Retrieved item title mismatch: {retrieved_item['title']} != {created_item['title']}"
    assert retrieved_item["description"] == created_item["description"], f"Retrieved item description mismatch: {retrieved_item['description']} != {created_item['description']}"
    assert retrieved_item["id"] == created_item["id"], f"Retrieved item id mismatch: {retrieved_item['id']} != {created_item['id']}"
    assert retrieved_item["owner_id"] == created_item["owner_id"], f"Retrieved item owner_id mismatch: {retrieved_item['owner_id']} != {created_item['owner_id']}"
