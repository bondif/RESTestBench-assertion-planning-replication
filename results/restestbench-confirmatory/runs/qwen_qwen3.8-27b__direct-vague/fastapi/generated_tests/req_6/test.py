import pytest
import requests
import uuid


BASE_URL = "http://localhost:8000"


def test_update_item_title_and_description_as_owner():
    """
    Test that an owner can update an item's title and description,
    and that the item retains the same id and owner after the update.
    """
    # Step 1: Create a user (or use existing credentials)
    # We'll register a new user to ensure we have a known owner
    email = f"test_owner_{uuid.uuid4().hex[:8]}@example.com"
    password = "TestPass123!"
    full_name = "Test Owner"

    # Register the user
    register_response = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json={
            "email": email,
            "password": password,
            "full_name": full_name
        }
    )
    assert register_response.status_code == 200, f"User registration failed: {register_response.text}"
    user_data = register_response.json()
    user_id = user_data["id"]

    # Step 2: Login to get access token
    login_response = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={
            "username": email,
            "password": password
        }
    )
    assert login_response.status_code == 200, f"Login failed: {login_response.text}"
    token_data = login_response.json()
    access_token = token_data["access_token"]

    # Set up auth headers
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }

    # Step 3: Create an item
    original_title = "Original Title"
    original_description = "Original Description"
    
    create_item_response = requests.post(
        f"{BASE_URL}/api/v1/items/",
        headers=headers,
        json={
            "title": original_title,
            "description": original_description
        }
    )
    assert create_item_response.status_code == 200, f"Item creation failed: {create_item_response.text}"
    item_data = create_item_response.json()
    item_id = item_data["id"]
    owner_id = item_data["owner_id"]
    
    # Verify the item was created with correct owner
    assert owner_id == user_id, f"Item owner mismatch: expected {user_id}, got {owner_id}"

    # Step 4: Update the item's title and description
    new_title = "Updated Title"
    new_description = "Updated Description"
    
    update_response = requests.put(
        f"{BASE_URL}/api/v1/items/{item_id}",
        headers=headers,
        json={
            "title": new_title,
            "description": new_description
        }
    )
    assert update_response.status_code == 200, f"Item update failed: {update_response.text}"
    updated_item = update_response.json()

    # Step 5: Verify the update succeeded
    assert updated_item["title"] == new_title, f"Title not updated: expected '{new_title}', got '{updated_item['title']}'"
    assert updated_item["description"] == new_description, f"Description not updated: expected '{new_description}', got '{updated_item['description']}'"

    # Step 6: Verify the item retains the same id
    assert updated_item["id"] == item_id, f"Item ID changed: expected {item_id}, got {updated_item['id']}"

    # Step 7: Verify the item retains the same owner
    assert updated_item["owner_id"] == owner_id, f"Item owner changed: expected {owner_id}, got {updated_item['owner_id']}"
    assert updated_item["owner_id"] == user_id, f"Item owner is not the original user: expected {user_id}, got {updated_item['owner_id']}"

    # Step 8: Verify by fetching the item again
    fetch_response = requests.get(
        f"{BASE_URL}/api/v1/items/{item_id}",
        headers=headers
    )
    assert fetch_response.status_code == 200, f"Failed to fetch updated item: {fetch_response.text}"
    fetched_item = fetch_response.json()
    
    assert fetched_item["id"] == item_id, f"Fetched item ID mismatch: expected {item_id}, got {fetched_item['id']}"
    assert fetched_item["title"] == new_title, f"Fetched item title mismatch: expected '{new_title}', got '{fetched_item['title']}'"
    assert fetched_item["description"] == new_description, f"Fetched item description mismatch: expected '{new_description}', got '{fetched_item['description']}'"
    assert fetched_item["owner_id"] == owner_id, f"Fetched item owner mismatch: expected {owner_id}, got {fetched_item['owner_id']}"
