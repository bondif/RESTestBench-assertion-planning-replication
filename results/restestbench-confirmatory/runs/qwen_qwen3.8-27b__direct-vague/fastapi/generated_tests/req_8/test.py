import pytest
import requests
import uuid
import time

BASE_URL = "http://localhost:8000"


def get_access_token(username: str, password: str) -> str:
    """Get an access token for the given user."""
    response = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={
            "username": username,
            "password": password,
            "grant_type": "password",
        },
    )
    assert response.status_code == 200, f"Failed to get access token: {response.text}"
    return response.json()["access_token"]


def create_user(email: str, password: str, full_name: str = None) -> dict:
    """Create a new user via the public signup endpoint."""
    payload = {
        "email": email,
        "password": password,
    }
    if full_name:
        payload["full_name"] = full_name
    
    response = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json=payload,
    )
    assert response.status_code == 200, f"Failed to create user: {response.text}"
    return response.json()


def create_item(token: str, title: str, description: str = None) -> dict:
    """Create a new item for the authenticated user."""
    payload = {"title": title}
    if description:
        payload["description"] = description
    
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.post(
        f"{BASE_URL}/api/v1/items/",
        json=payload,
        headers=headers,
    )
    assert response.status_code == 200, f"Failed to create item: {response.text}"
    return response.json()


def test_user_cannot_update_another_users_item():
    """
    Verify that a user cannot update another user's item.
    
    Steps:
    1. Create two distinct users (user1 and user2).
    2. Get access tokens for both users.
    3. User1 creates an item.
    4. User2 attempts to update User1's item.
    5. Assert that the update fails with a 403 Forbidden status code.
    """
    # Generate unique emails to avoid conflicts
    unique_suffix = str(uuid.uuid4())[:8]
    user1_email = f"user1_{unique_suffix}@test.com"
    user2_email = f"user2_{unique_suffix}@test.com"
    password = "TestPass123!"
    
    # Step 1: Create two users
    user1 = create_user(user1_email, password, "User One")
    user2 = create_user(user2_email, password, "User Two")
    
    assert user1["id"] != user2["id"], "Users should have different IDs"
    
    # Step 2: Get access tokens for both users
    token1 = get_access_token(user1_email, password)
    token2 = get_access_token(user2_email, password)
    
    # Step 3: User1 creates an item
    item_title = f"Item for User1 {unique_suffix}"
    item = create_item(token1, item_title, "This item belongs to User1")
    
    assert item["owner_id"] == user1["id"], "Item should belong to User1"
    item_id = item["id"]
    
    # Step 4: User2 attempts to update User1's item
    headers = {"Authorization": f"Bearer {token2}"}
    update_payload = {
        "title": "Hacked Item Title",
        "description": "This should not be allowed",
    }
    
    response = requests.put(
        f"{BASE_URL}/api/v1/items/{item_id}",
        json=update_payload,
        headers=headers,
    )
    
    # Step 5: Assert that the update fails with 403 Forbidden
    assert response.status_code == 403, (
        f"Expected 403 Forbidden when User2 tries to update User1's item, "
        f"but got {response.status_code}: {response.text}"
    )
    
    # Verify the item was not actually modified
    headers1 = {"Authorization": f"Bearer {token1}"}
    verify_response = requests.get(
        f"{BASE_URL}/api/v1/items/{item_id}",
        headers=headers1,
    )
    assert verify_response.status_code == 200, f"Failed to verify item: {verify_response.text}"
    verified_item = verify_response.json()
    
    assert verified_item["title"] == item_title, (
        f"Item title should remain unchanged, but got: {verified_item['title']}"
    )
    assert verified_item["owner_id"] == user1["id"], (
        f"Item owner should remain User1, but got: {verified_item['owner_id']}"
    )
