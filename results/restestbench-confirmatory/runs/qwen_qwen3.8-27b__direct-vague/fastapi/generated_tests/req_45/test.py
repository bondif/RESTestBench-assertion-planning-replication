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
    assert response.status_code == 200, f"Failed to login as admin: {response.text}"
    token_data = response.json()
    assert "access_token" in token_data, f"Access token not in response: {token_data}"
    return token_data["access_token"]


def create_test_user(admin_token):
    """Create a test user using admin credentials."""
    unique_email = f"testuser_{uuid.uuid4().hex[:8]}@example.com"
    response = requests.post(
        f"{BASE_URL}/api/v1/users/",
        headers={
            "Authorization": f"Bearer {admin_token}",
            "Content-Type": "application/json"
        },
        json={
            "email": unique_email,
            "password": "password123",
            "full_name": "Test User"
        }
    )
    assert response.status_code == 200, f"Failed to create test user: {response.text}"
    user_data = response.json()
    assert "id" in user_data, f"User ID not in response: {user_data}"
    assert "email" in user_data, f"User email not in response: {user_data}"
    return user_data


def create_test_item(user_token, title=None):
    """Create a test item for the user."""
    if title is None:
        title = f"Test Item {uuid.uuid4().hex[:8]}"
    response = requests.post(
        f"{BASE_URL}/api/v1/items/",
        headers={
            "Authorization": f"Bearer {user_token}",
            "Content-Type": "application/json"
        },
        json={
            "title": title,
            "description": "Test item description"
        }
    )
    assert response.status_code == 200, f"Failed to create item: {response.text}"
    item_data = response.json()
    assert "id" in item_data, f"Item ID not in response: {item_data}"
    assert "owner_id" in item_data, f"Item owner_id not in response: {item_data}"
    return item_data


def get_user_items(user_token):
    """Get all items for the user."""
    response = requests.get(
        f"{BASE_URL}/api/v1/items/",
        headers={
            "Authorization": f"Bearer {user_token}"
        }
    )
    assert response.status_code == 200, f"Failed to get items: {response.text}"
    items_data = response.json()
    assert "data" in items_data, f"Items data not in response: {items_data}"
    assert "count" in items_data, f"Items count not in response: {items_data}"
    return items_data


def test_admin_delete_user_deletes_items():
    """
    Test that deleting a user as admin also deletes all their items.
    """
    # Step 1: Get admin token
    admin_token = get_admin_token()
    
    # Step 2: Create a test user
    test_user = create_test_user(admin_token)
    user_id = test_user["id"]
    user_email = test_user["email"]
    
    # Step 3: Login as the test user to get their token
    response = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={
            "username": user_email,
            "password": "password123",
            "grant_type": "password"
        }
    )
    assert response.status_code == 200, f"Failed to login as test user: {response.text}"
    user_token = response.json()["access_token"]
    
    # Step 4: Create multiple items for the test user
    item1 = create_test_item(user_token, "Item 1")
    item2 = create_test_item(user_token, "Item 2")
    item3 = create_test_item(user_token, "Item 3")
    
    item_ids = [item1["id"], item2["id"], item3["id"]]
    
    # Step 5: Verify items exist
    items_before = get_user_items(user_token)
    assert items_before["count"] >= 3, f"Expected at least 3 items, got {items_before['count']}"
    
    # Verify all created items are in the list
    item_ids_in_response = [item["id"] for item in items_before["data"]]
    for item_id in item_ids:
        assert item_id in item_ids_in_response, f"Item {item_id} not found in user's items"
    
    # Step 6: Delete the user as admin
    response = requests.delete(
        f"{BASE_URL}/api/v1/users/{user_id}",
        headers={
            "Authorization": f"Bearer {admin_token}"
        }
    )
    assert response.status_code == 200, f"Failed to delete user: {response.text}"
    delete_response = response.json()
    assert "message" in delete_response, f"Message not in delete response: {delete_response}"
    
    # Step 7: Verify the user is deleted
    response = requests.get(
        f"{BASE_URL}/api/v1/users/{user_id}",
        headers={
            "Authorization": f"Bearer {admin_token}"
        }
    )
    assert response.status_code == 404, f"User should be deleted, got status {response.status_code}: {response.text}"
    
    # Step 8: Verify all items belonging to the deleted user are also deleted
    # Try to access each item - they should return 404
    for item_id in item_ids:
        response = requests.get(
            f"{BASE_URL}/api/v1/items/{item_id}",
            headers={
                "Authorization": f"Bearer {admin_token}"
            }
        )
        assert response.status_code == 404, f"Item {item_id} should be deleted, got status {response.status_code}: {response.text}"
    
    # Step 9: Verify no items remain for the deleted user by checking items list
    # Since the user is deleted, we can't use their token, but we can check as admin
