import pytest
import requests
import uuid

BASE_URL = "http://localhost:8000"


def get_admin_token():
    response = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={
            "username": "admin@example.com",
            "password": "password123",
            "grant_type": "password",
        },
    )
    assert response.status_code == 200
    return response.json()["access_token"]


def create_user(admin_token, email, password, full_name):
    response = requests.post(
        f"{BASE_URL}/api/v1/users/",
        headers={"Authorization": f"Bearer {admin_token}"},
        json={
            "email": email,
            "password": password,
            "full_name": full_name,
        },
    )
    assert response.status_code == 200
    return response.json()


def login_user(email, password):
    response = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={
            "username": email,
            "password": password,
            "grant_type": "password",
        },
    )
    assert response.status_code == 200
    return response.json()["access_token"]


def create_item(token, title, description=None):
    payload = {"title": title}
    if description is not None:
        payload["description"] = description
    response = requests.post(
        f"{BASE_URL}/api/v1/items/",
        headers={"Authorization": f"Bearer {token}"},
        json=payload,
    )
    assert response.status_code == 200
    return response.json()


def get_items(token, skip=0, limit=100):
    response = requests.get(
        f"{BASE_URL}/api/v1/items/",
        headers={"Authorization": f"Bearer {token}"},
        params={"skip": skip, "limit": limit},
    )
    assert response.status_code == 200
    return response.json()


def delete_user_me(token):
    response = requests.delete(
        f"{BASE_URL}/api/v1/users/me",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 200
    return response.json()


def test_user_deletion_cascades_to_items():
    admin_token = get_admin_token()

    # Create two users
    user1_email = f"user1_{uuid.uuid4().hex[:8]}@example.com"
    user1_password = "password123"
    user1 = create_user(admin_token, user1_email, user1_password, "User One")
    user1_id = user1["id"]

    user2_email = f"user2_{uuid.uuid4().hex[:8]}@example.com"
    user2_password = "password123"
    user2 = create_user(admin_token, user2_email, user2_password, "User Two")
    user2_id = user2["id"]

    # Login as both users
    user1_token = login_user(user1_email, user1_password)
    user2_token = login_user(user2_email, user2_password)

    # Create items for user1
    item1_title = f"Item1_{uuid.uuid4().hex[:8]}"
    item1 = create_item(user1_token, item1_title, "Description for item1")
    item1_id = item1["id"]
    assert item1["owner_id"] == user1_id

    item2_title = f"Item2_{uuid.uuid4().hex[:8]}"
    item2 = create_item(user1_token, item2_title, "Description for item2")
    item2_id = item2["id"]
    assert item2["owner_id"] == user1_id

    # Create an item for user2
    item3_title = f"Item3_{uuid.uuid4().hex[:8]}"
    item3 = create_item(user2_token, item3_title, "Description for item3")
    item3_id = item3["id"]
    assert item3["owner_id"] == user2_id

    # Verify items exist before deletion
    items_before = get_items(admin_token)
    item_ids_before = {item["id"] for item in items_before["data"]}
    assert item1_id in item_ids_before
    assert item2_id in item_ids_before
    assert item3_id in item_ids_before

    # Delete user1's account
    delete_user_me(user1_token)

    # Verify user1's items are deleted
    items_after = get_items(admin_token)
    item_ids_after = {item["id"] for item in items_after["data"]}
    assert item1_id not in item_ids_after
    assert item2_id not in item_ids_after

    # Verify user2's item remains intact
    assert item3_id in item_ids_after
