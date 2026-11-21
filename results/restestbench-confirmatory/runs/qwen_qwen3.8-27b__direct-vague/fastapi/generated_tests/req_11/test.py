```python
import pytest
import requests
import uuid
import time

BASE_URL = "http://localhost:8000"


def generate_unique_email():
    return f"test_{uuid.uuid4().hex[:8]}@example.com"


def register_user(email, password, full_name):
    """Register a new user via the public signup endpoint."""
    url = f"{BASE_URL}/api/v1/users/signup"
    payload = {
        "email": email,
        "password": password,
        "full_name": full_name
    }
    response = requests.post(url, json=payload)
    return response


def login_user(email, password):
    """Login and get access token."""
    url = f"{BASE_URL}/api/v1/login/access-token"
    data = {
        "username": email,
        "password": password
    }
    response = requests.post(url, data=data)
    return response


def create_item(access_token, title, description=None):
    """Create a new item."""
    url = f"{BASE_URL}/api/v1/items/"
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }
    payload = {"title": title}
    if description is not None:
        payload["description"] = description
    response = requests.post(url, headers=headers, json=payload)
    return response


def delete_item(access_token, item_id):
    """Delete an item by ID."""
    url = f"{BASE_URL}/api/v1/items/{item_id}"
    headers = {
        "Authorization": f"Bearer {access_token}"
    }
    response = requests.delete(url, headers=headers)
    return response


def get_item(access_token, item_id):
    """Get an item by ID."""
    url = f"{BASE_URL}/api/v1/items/{item_id}"
    headers = {
        "Authorization": f"Bearer {access_token}"
    }
    response = requests.get(url, headers=headers)
    return response


def test_second_user_cannot_delete_another_users_item():
    """
    Verify that a second user cannot delete an item created by another user.
    
    Steps:
    1. Register two distinct users (User A and User B).
    2. Login as User A and create an item.
    3. Login as User B.
    4. Attempt to delete User A's item using User B's token.
    5. Assert that the deletion fails (non-200 status code, e.g., 403 or 404).
    6. Verify the item still exists by fetching it as User A.
    """
    # Generate unique credentials for two users
    password = "TestPass123!"
    user_a_email = generate_unique_email()
    user_b_email = generate_unique_email()
    
    # Step 1: Register User A
    resp_a = register_user(user_a_email, password, "User A")
    assert resp_a.status_code == 200, f"Failed to register User A: {resp_a.text}"
    user_a_data = resp_a.json()
    assert "id" in user_a_data, "User A registration response missing 'id'"
    assert user_a_data["email"] == user_a_email
    
    # Step 2: Register User B
    resp_b = register_user(user_b_email, password, "User B")
    assert resp_b.status_code == 200, f"Failed to register User B: {resp_b.text}"
    user_b_data = resp_b.json()
    assert "id" in user_b_data, "User B registration response missing 'id'"
    assert user_b_data["email"] == user_b_email
    
    # Ensure users are distinct
    assert user_a_data["id"] != user_b_data["id"], "User A and User B should have different IDs"
    
    # Step 3: Login as User A
    login_resp_a = login_user(user_a_email, password)
    assert login_resp_a.status_code == 200, f"Failed to login as User A: {login_resp_a.text}"
    token_a = login_resp_a.json()["access_token"]
    assert token_a, "Access token for User A is empty"
    
    # Step 4: Login as User B
    login_resp_b = login_user(user_b_email, password)
    assert login_resp_b.status_code == 200, f"Failed to login as User B: {login_resp_b.text}"
    token_b = login_resp_b.json()["access_token"]
    assert token_b, "Access token for User B is empty"
    
    # Step 5: User A creates an item
    item_title = f"Item for User A {uuid.uuid4().hex[:6]}"
    create_resp = create_item(token_a, item_title, "Created by User A")
    assert create_resp.status_code == 200, f"Failed to create item for User A: {create_resp.text}"
    item_data = create_resp.json()
    assert "id" in item_data, "Created item response missing 'id'"
    assert "owner_id" in item_data, "Created item response missing 'owner_id'"
    item_id = item_data["id"]
    owner_id = item_data["owner_id"]
    
    # Verify the item belongs to User A
    assert owner_id == user_a_data["id"], f"Item owner_id {owner_id} does not match User A id {user_a_data['id']}"
    
    # Step 6: User B attempts to delete User A's item
    delete_resp = delete_item(token_b, item_id)
    
    # The deletion should fail. Common status codes for forbidden access are 403 or 404.
    # We assert it is NOT a success (200).
    assert delete_resp.status_code != 200, (
        f"User B was able to delete User A's item. "
        f"Status code: {delete_resp.status_code}, Response: {delete_resp.text}"
    )
    
    # Typically, this should be a 403 Forbidden or 404 Not Found
    assert delete_resp.status_code in [403, 404], (
        f"Expected 403 or 404 when User B tries to delete User A's item, "
        f"but got {delete_resp.status_code}: {delete_resp.text}"
    )
    
    # Step 7: Verify the item still exists by fetching it as User A
    get_resp = get_item(token_a, item_id)
    assert get_resp.status_code == 200, (
        f"Item should still exist after failed deletion attempt
