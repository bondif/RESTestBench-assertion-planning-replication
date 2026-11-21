import pytest
import requests
import uuid
import time

BASE_URL = "http://localhost:8000"


def generate_email():
    return f"test_{uuid.uuid4().hex[:8]}@example.com"


def login(username, password):
    """Login and return access token."""
    url = f"{BASE_URL}/api/v1/login/access-token"
    data = {
        "username": username,
        "password": password,
        "grant_type": "password"
    }
    response = requests.post(url, data=data)
    assert response.status_code == 200, f"Login failed: {response.text}"
    return response.json()["access_token"]


def create_user(email, password, full_name="Test User"):
    """Create a new user via signup endpoint."""
    url = f"{BASE_URL}/api/v1/users/signup"
    payload = {
        "email": email,
        "password": password,
        "full_name": full_name
    }
    response = requests.post(url, json=payload)
    assert response.status_code == 200, f"User creation failed: {response.text}"
    return response.json()


def create_item(token, title, description=None):
    """Create a new item."""
    url = f"{BASE_URL}/api/v1/items/"
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    payload = {"title": title}
    if description:
        payload["description"] = description
    response = requests.post(url, headers=headers, json=payload)
    assert response.status_code == 200, f"Item creation failed: {response.text}"
    return response.json()


def test_second_user_cannot_read_another_users_item():
    """
    Verify that a second user cannot read another user's item.
    Confirm access is denied.
    """
    # Generate unique emails for two users
    email1 = generate_email()
    email2 = generate_email()
    password = "TestPass123!"
    
    # Create first user
    user1 = create_user(email1, password, "User One")
    assert user1["email"] == email1
    assert "id" in user1
    
    # Create second user
    user2 = create_user(email2, password, "User Two")
    assert user2["email"] == email2
    assert "id" in user2
    
    # Login as first user and get token
    token1 = login(email1, password)
    assert token1 is not None and len(token1) > 0
    
    # Login as second user and get token
    token2 = login(email2, password)
    assert token2 is not None and len(token2) > 0
    
    # First user creates an item
    item_title = f"Secret Item {uuid.uuid4().hex[:8]}"
    item = create_item(token1, item_title, "This is a private item")
    assert item["title"] == item_title
    assert item["owner_id"] == user1["id"]
    item_id = item["id"]
    assert item_id is not None
    
    # Second user tries to read the first user's item
    url = f"{BASE_URL}/api/v1/items/{item_id}"
    headers = {
        "Authorization": f"Bearer {token2}"
    }
    response = requests.get(url, headers=headers)
    
    # Access should be denied - expect 403 Forbidden or 404 Not Found
    # In most implementations, accessing another user's resource returns 403 or 404
    assert response.status_code in [403, 404], (
        f"Expected access denied (403 or 404), but got {response.status_code}: {response.text}"
    )
    
    # Verify the response does NOT contain the item data
    if response.status_code == 404:
        # 404 typically means the resource is not found (hidden from other users)
        assert "title" not in response.json() or response.json().get("title") != item_title
    elif response.status_code == 403:
        # 403 means forbidden - should not contain item data
        body = response.json()
        assert "title" not in body or body.get("title") != item_title
        assert "id" not in body or body.get("id") != item_id
    
    # Additionally verify that the first user CAN still read their own item
    headers1 = {
        "Authorization": f"Bearer {token1}"
    }
    response_own = requests.get(url, headers=headers1)
    assert response_own.status_code == 200, f"Owner should be able to read own item: {response_own.text}"
    own_item = response_own.json()
    assert own_item["id"] == item_id
    assert own_item["title"] == item_title
    assert own_item["owner_id"] == user1["id"]
