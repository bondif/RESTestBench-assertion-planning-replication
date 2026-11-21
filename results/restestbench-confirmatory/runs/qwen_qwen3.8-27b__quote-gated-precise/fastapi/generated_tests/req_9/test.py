import requests
import pytest

BASE_URL = "http://localhost:8000"


def test_superuser_create_and_delete_item():
    # Authenticate as superuser
    login_response = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={
            "username": "admin@example.com",
            "password": "password123",
            "grant_type": "password"
        }
    )
    assert login_response.status_code == 200, f"Login failed with status {login_response.status_code}"
    token_data = login_response.json()
    access_token = token_data["access_token"]
    headers = {"Authorization": f"Bearer {access_token}"}

    # Create an item
    item_payload = {
        "title": "Test Item",
        "description": "A test item for deletion"
    }
    create_response = requests.post(
        f"{BASE_URL}/api/v1/items/",
        json=item_payload,
        headers=headers
    )
    assert create_response.status_code == 200, f"Item creation failed with status {create_response.status_code}"
    item_data = create_response.json()
    item_id = item_data["id"]

    # Delete the created item
    delete_response = requests.delete(
        f"{BASE_URL}/api/v1/items/{item_id}",
        headers=headers
    )
    
    # Assertion 1: The deletion request returns HTTP status code 200
    assert delete_response.status_code == 200, f"Deletion failed with status {delete_response.status_code}"
    
    # Assertion 2: The deletion response JSON contains the message "Item deleted successfully"
    delete_json = delete_response.json()
    assert delete_json.get("message") == "Item deleted successfully", f"Unexpected message: {delete_json.get('message')}"

    # Confirm the item was actually deleted by attempting to retrieve it
    get_response = requests.get(
        f"{BASE_URL}/api/v1/items/{item_id}",
        headers=headers
    )
    
    # Assertion 3: Retrieving the deleted item via the GET endpoint returns HTTP status code 404
    assert get_response.status_code == 404, f"Expected 404 but got {get_response.status_code}"
