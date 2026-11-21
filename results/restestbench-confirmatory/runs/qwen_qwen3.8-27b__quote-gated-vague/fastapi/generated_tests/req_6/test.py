import pytest
import requests
import uuid


BASE_URL = "http://localhost:8000"


def test_update_item_title_and_description_as_owner():
    # Step 1: Register a new user
    email = f"test_{uuid.uuid4().hex[:8]}@example.com"
    password = "testpass123"
    full_name = "Test User"

    register_resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json={
            "email": email,
            "password": password,
            "full_name": full_name,
        },
    )
    assert register_resp.status_code == 200, f"Registration failed: {register_resp.text}"
    user_data = register_resp.json()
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
    item_title = "Original Title"
    item_description = "Original Description"
    create_item_resp = requests.post(
        f"{BASE_URL}/api/v1/items/",
        headers=headers,
        json={
            "title": item_title,
            "description": item_description,
        },
    )
    assert create_item_resp.status_code == 200, f"Item creation failed: {create_item_resp.text}"
    item_data = create_item_resp.json()
    item_id = item_data["id"]
    original_owner_id = item_data["owner_id"]

    # Step 4: Update the item's title and description
    new_title = "Updated Title"
    new_description = "Updated Description"
    update_resp = requests.put(
        f"{BASE_URL}/api/v1/items/{item_id}",
        headers=headers,
        json={
            "title": new_title,
            "description": new_description,
        },
    )

    # Assertion 1: The update operation succeeds.
    assert update_resp.status_code == 200, f"Update failed: {update_resp.text}"

    updated_item = update_resp.json()

    # Assertion 2: The item retains the same id after the update.
    assert updated_item["id"] == item_id, "Item ID changed after update"

    # Assertion 3: The item retains the same owner after the update.
    assert updated_item["owner_id"] == original_owner_id, "Item owner changed after update"

    # Cleanup: Delete the item
    delete_resp = requests.delete(
        f"{BASE_URL}/api/v1/items/{item_id}",
        headers=headers,
    )
    # We don't assert on cleanup success as it's not part of the planned assertions,
    # but it's good practice to clean up.
