import requests
import uuid
import pytest

BASE_URL = "http://localhost:8000"


def test_update_item_title_and_description_as_owner():
    # Step 1: Create a user
    email = f"test_{uuid.uuid4().hex[:8]}@example.com"
    password = "testpass123"
    full_name = "Test User"

    signup_resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json={
            "email": email,
            "password": password,
            "full_name": full_name,
        },
    )
    assert signup_resp.status_code == 200, f"Signup failed: {signup_resp.text}"
    user_data = signup_resp.json()
    user_id = user_data["id"]

    # Step 2: Login to get access token
    login_resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={
            "username": email,
            "password": password,
        },
    )
    assert login_resp.status_code == 200, f"Login failed: {login_resp.text}"
    token_data = login_resp.json()
    access_token = token_data["access_token"]
    headers = {"Authorization": f"Bearer {access_token}"}

    # Step 3: Create an item
    original_title = "Original Title"
    original_description = "Original Description"
    create_item_resp = requests.post(
        f"{BASE_URL}/api/v1/items/",
        json={
            "title": original_title,
            "description": original_description,
        },
        headers=headers,
    )
    assert create_item_resp.status_code == 200, f"Create item failed: {create_item_resp.text}"
    item_data = create_item_resp.json()
    item_id = item_data["id"]
    original_owner_id = item_data["owner_id"]

    # Step 4: Update the item's title and description
    new_title = "Updated Title"
    new_description = "Updated Description"
    update_resp = requests.put(
        f"{BASE_URL}/api/v1/items/{item_id}",
        json={
            "title": new_title,
            "description": new_description,
        },
        headers=headers,
    )

    # Assertion 1: The PUT request returns a successful response (200 OK)
    assert update_resp.status_code == 200, f"Update item failed: {update_resp.text}"

    updated_item = update_resp.json()

    # Assertion 2: The updated item's title matches the new title
    assert updated_item["title"] == new_title, f"Title mismatch: expected {new_title}, got {updated_item['title']}"

    # Assertion 3: The updated item's description matches the new description
    assert updated_item["description"] == new_description, f"Description mismatch: expected {new_description}, got {updated_item['description']}"

    # Assertion 4: The updated item retains the same ID as the original item
    assert updated_item["id"] == item_id, f"ID mismatch: expected {item_id}, got {updated_item['id']}"

    # Assertion 5: The updated item retains the same owner_id as the original item
    assert updated_item["owner_id"] == original_owner_id, f"Owner ID mismatch: expected {original_owner_id}, got {updated_item['owner_id']}"
