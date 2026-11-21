import uuid
import requests
import pytest

BASE_URL = "http://localhost:8000"


def test_create_two_items_and_fetch_all():
    # Step 1: Create first item
    item1_payload = {
        "title": "Test Item 1",
        "description": "First test item"
    }
    resp1 = requests.post(f"{BASE_URL}/api/v1/items/", json=item1_payload)
    assert resp1.status_code == 200, f"Expected 200, got {resp1.status_code}"
    
    body1 = resp1.json()
    assert "id" in body1, "Response body missing 'id' field"
    # Validate UUID
    try:
        uuid.UUID(body1["id"])
    except (ValueError, AttributeError):
        pytest.fail(f"'id' field is not a valid UUID: {body1['id']}")
    
    assert "title" in body1, "Response body missing 'title' field"
    assert body1["title"] == item1_payload["title"], f"Title mismatch: expected {item1_payload['title']}, got {body1['title']}"
    
    item1_id = body1["id"]

    # Step 2: Create second item
    item2_payload = {
        "title": "Test Item 2",
        "description": "Second test item"
    }
    resp2 = requests.post(f"{BASE_URL}/api/v1/items/", json=item2_payload)
    assert resp2.status_code == 200, f"Expected 200, got {resp2.status_code}"
    
    body2 = resp2.json()
    assert "id" in body2, "Response body missing 'id' field"
    # Validate UUID
    try:
        uuid.UUID(body2["id"])
    except (ValueError, AttributeError):
        pytest.fail(f"'id' field is not a valid UUID: {body2['id']}")
    
    assert "title" in body2, "Response body missing 'title' field"
    assert body2["title"] == item2_payload["title"], f"Title mismatch: expected {item2_payload['title']}, got {body2['title']}"
    
    item2_id = body2["id"]

    # Step 3: Fetch all items
    resp3 = requests.get(f"{BASE_URL}/api/v1/items/")
    assert resp3.status_code == 200, f"Expected 200, got {resp3.status_code}"
    
    body3 = resp3.json()
    assert "data" in body3, "Response body missing 'data' field"
    assert isinstance(body3["data"], list), "'data' field is not an array"
    
    data = body3["data"]
    
    # Check if item1 is in the list
    item1_found = any(item.get("id") == item1_id for item in data)
    assert item1_found, f"First created item (id={item1_id}) not found in fetched items"
    
    # Check if item2 is in the list
    item2_found = any(item.get("id") == item2_id for item in data)
    assert item2_found, f"Second created item (id={item2_id}) not found in fetched items"
