import uuid
import requests
import pytest

BASE_URL = "http://localhost:8000"


def test_create_and_retrieve_item():
    # First, we need to get an access token
    login_data = {
        "username": "admin@example.com",
        "password": "admin12345"
    }
    login_response = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data=login_data
    )
    assert login_response.status_code == 200, f"Login failed: {login_response.text}"
    token_data = login_response.json()
    access_token = token_data["access_token"]
    headers = {"Authorization": f"Bearer {access_token}"}

    # Create a new item
    item_title = "Test Item"
    item_payload = {
        "title": item_title,
        "description": "A test item"
    }
    create_response = requests.post(
        f"{BASE_URL}/api/v1/items/",
        json=item_payload,
        headers=headers
    )
    
    # Assertion 1: POST /api/v1/items/ returns 200
    assert create_response.status_code == 200, f"Create item failed: {create_response.text}"
    
    created_item = create_response.json()
    
    # Assertion 2: Response contains 'id' field that is a valid UUID string
    assert "id" in created_item, "Created item response missing 'id' field"
    try:
        uuid.UUID(created_item["id"])
    except ValueError:
        pytest.fail(f"Created item 'id' is not a valid UUID: {created_item['id']}")
    
    # Assertion 3: Response contains 'title' field matching the request
    assert "title" in created_item, "Created item response missing 'title' field"
    assert created_item["title"] == item_title, f"Title mismatch: expected {item_title}, got {created_item['title']}"
    
    item_id = created_item["id"]
    owner_id = created_item.get("owner_id")
    
    # Retrieve the item
    retrieve_response = requests.get(
        f"{BASE_URL}/api/v1/items/{item_id}",
        headers=headers
    )
    
    # Assertion 4: GET /api/v1/items/{id} returns 200
    assert retrieve_response.status_code == 200, f"Retrieve item failed: {retrieve_response.text}"
    
    retrieved_item = retrieve_response.json()
    
    # Assertion 5: 'title' field matches creation response
    assert "title" in retrieved_item, "Retrieved item response missing 'title' field"
    assert retrieved_item["title"] == created_item["title"], f"Title mismatch between create and retrieve: {created_item['title']} vs {retrieved_item['title']}"
    
    # Assertion 6: 'id' field matches creation response
    assert "id" in retrieved_item, "Retrieved item response missing 'id' field"
    assert retrieved_item["id"] == created_item["id"], f"ID mismatch between create and retrieve: {created_item['id']} vs {retrieved_item['id']}"
    
    # Assertion 7: 'owner_id' field matches creation response
    assert "owner_id" in retrieved_item, "Retrieved item response missing 'owner_id' field"
    assert "owner_id" in created_item, "Created item response missing 'owner_id' field"
    assert retrieved_item["owner_id"] == created_item["owner_id"], f"Owner ID mismatch between create and retrieve: {created_item['owner_id']} vs {retrieved_item['owner_id']}"
