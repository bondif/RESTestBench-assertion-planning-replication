```python
import pytest
import requests
import uuid
import time

BASE_URL = "http://localhost:8000"
ADMIN_EMAIL = "admin@example.com"
ADMIN_PASSWORD = "password123"


def get_admin_token():
    """Get admin access token."""
    response = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={
            "username": ADMIN_EMAIL,
            "password": ADMIN_PASSWORD,
            "grant_type": "password"
        }
    )
    assert response.status_code == 200, f"Failed to get admin token: {response.text}"
    return response.json()["access_token"]


def create_test_user(admin_token):
    """Create a test user using admin credentials."""
    test_email = f"test_user_{uuid.uuid4().hex[:8]}@example.com"
    test_password = "password123"
    
    headers = {
        "Authorization": f"Bearer {admin_token}",
        "Content-Type": "application/json"
    }
    
    response = requests.post(
        f"{BASE_URL}/api/v1/users/",
        headers=headers,
        json={
            "email": test_email,
            "password": test_password,
            "full_name": "Test User"
        }
    )
    assert response.status_code == 200, f"Failed to create test user: {response.text}"
    return response.json()


def get_user_token(email, password):
    """Get access token for a user."""
    response = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={
            "username": email,
            "password": password,
            "grant_type": "password"
        }
    )
    assert response.status_code == 200, f"Failed to get user token: {response.text}"
    return response.json()["access_token"]


def create_item(user_token, title, description=None):
    """Create an item for a user."""
    headers = {
        "Authorization": f"Bearer {user_token}",
        "Content-Type": "application/json"
    }
    
    item_data = {"title": title}
    if description:
        item_data["description"] = description
    
    response = requests.post(
        f"{BASE_URL}/api/v1/items/",
        headers=headers,
        json=item_data
    )
    assert response.status_code == 200, f"Failed to create item: {response.text}"
    return response.json()


def get_items(user_token):
    """Get all items for a user."""
    headers = {
        "Authorization": f"Bearer {user_token}"
    }
    
    response = requests.get(
        f"{BASE_URL}/api/v1/items/",
        headers=headers
    )
    assert response.status_code == 200, f"Failed to get items: {response.text}"
    return response.json()


def delete_user_me(user_token):
    """Delete the user's own account."""
    headers = {
        "Authorization": f"Bearer {user_token}"
    }
    
    response = requests.delete(
        f"{BASE_URL}/api/v1/users/me",
        headers=headers
    )
    return response


def test_delete_own_account_deletes_all_items():
    """
    Test that when a user deletes their own account, all their items are also deleted.
    """
    # Step 1: Get admin token
    admin_token = get_admin_token()
    
    # Step 2: Create a test user
    test_user = create_test_user(admin_token)
    test_user_email = test_user["email"]
    test_user_id = test_user["id"]
    
    # Step 3: Get token for the test user
    test_user_token = get_user_token(test_user_email, "password123")
    
    # Step 4: Create multiple items for the test user
    item1 = create_item(test_user_token, "Test Item 1", "First test item")
    item2 = create_item(test_user_token, "Test Item 2", "Second test item")
    item3 = create_item(test_user_token, "Test Item 3", "Third test item")
    
    item_ids = [item1["id"], item2["id"], item3["id"]]
    
    # Verify items were created
    items_before = get_items(test_user_token)
    assert items_before["count"] >= 3, f"Expected at least 3 items, got {items_before['count']}"
    
    # Verify all our items are in the list
    item_ids_in_response = [item["id"] for item in items_before["data"]]
    for item_id in item_ids:
        assert item_id in item_ids_in_response, f"Item {item_id} not found in items list"
    
    # Step 5: Delete the user's own account
    delete_response = delete_user_me(test_user_token)
    assert delete_response.status_code == 200, f"Failed to delete user: {delete_response.text}"
    assert "message" in delete_response.json(), "Response should contain a message field"
    
    # Step 6: Verify that the user's items are deleted
    # Try to get items with the old token - should fail or return empty
    # First, let's try to access items with the deleted user's token
    headers = {
        "Authorization": f"Bearer {test_user_token}"
    }
    
    # The token might still be valid for a short time, so let's check if items are gone
    # We'll use admin to verify the items are deleted
    admin_headers = {
        "Authorization": f"Bearer {admin_token}"
    }
    
    # Get all items as admin and verify our items are not there
    all_items_response = requests.get(
        f"{BASE_URL}/api/v1/items/",
        headers=admin_headers
    )
    assert all_items_response.status_code == 200, f"Failed to get all items: {all_items_response.text}"
    
    all_items = all_items_response.json()
    all_item_ids = [item["id"] for item in all_items["data"]]
    
    # Verify that none of the deleted user's items exist anymore
    for item_id in item_ids:
        assert item_id not in all_item_ids, f"Item {item_id} should have been deleted when user was deleted"
    
    # Also verify that trying to access a specific item returns 404
    for item_id in item_ids:
        item_response = requests.get(
            f"{BASE_URL}/api/v1/items/{item_id}",
            headers=admin_headers
        )
        assert item_response.status_code == 4
