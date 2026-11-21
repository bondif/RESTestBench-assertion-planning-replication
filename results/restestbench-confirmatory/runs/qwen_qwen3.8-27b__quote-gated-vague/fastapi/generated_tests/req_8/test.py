import pytest
import requests
import uuid
import time

BASE_URL = "http://localhost:8000"


def get_token(username: str, password: str) -> str:
    resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={
            "grant_type": "password",
            "username": username,
            "password": password,
        },
    )
    assert resp.status_code == 200, f"Login failed: {resp.text}"
    return resp.json()["access_token"]


def create_user(token: str, email: str, password: str, full_name: str) -> dict:
    resp = requests.post(
        f"{BASE_URL}/api/v1/users/",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "email": email,
            "password": password,
            "full_name": full_name,
        },
    )
    assert resp.status_code == 200, f"User creation failed: {resp.text}"
    return resp.json()


def create_item(token: str, title: str, description: str = None) -> dict:
    payload = {"title": title}
    if description is not None:
        payload["description"] = description
    resp = requests.post(
        f"{BASE_URL}/api/v1/items/",
        headers={"Authorization": f"Bearer {token}"},
        json=payload,
    )
    assert resp.status_code == 200, f"Item creation failed: {resp.text}"
    return resp.json()


def test_user_cannot_update_another_users_item():
    # Use a unique suffix to avoid conflicts
    suffix = str(uuid.uuid4())[:8]
    admin_email = f"admin_{suffix}@example.com"
    admin_password = "adminpass123"
    admin_full_name = "Admin User"

    user1_email = f"user1_{suffix}@example.com"
    user1_password = "user1pass123"
    user1_full_name = "User One"

    user2_email = f"user2_{suffix}@example.com"
    user2_password = "user2pass123"
    user2_full_name = "User Two"

    # 1. Create admin user (or use existing superuser if available, but creating is safer for isolation)
    # Note: The API requires a superuser to create other users. 
    # In a typical test setup, a superuser might already exist. 
    # However, the spec doesn't provide a way to create a superuser via the public API without one.
    # Let's assume we can create a user via /api/v1/users/signup which doesn't require auth, 
    # but that creates a regular user. 
    # To create another user, we need a superuser token.
    # Since we don't have a guaranteed superuser, let's try to use the private endpoint if accessible, 
    # or assume the test environment has a default superuser.
    # Actually, looking at the spec, /api/v1/users/ POST requires OAuth2PasswordBearer.
    # /api/v1/users/signup does NOT require auth.
    
    # Strategy:
    # 1. Register User 1 via signup.
    # 2. Login as User 1.
    # 3. We need a second user. We cannot create User 2 via User 1's token unless User 1 is superuser.
    # 4. Let's register User 2 via signup as well.
    # 5. Now we have two regular users.
    # 6. User 1 creates an item.
    # 7. User 2 tries to update User 1's item.
    # 8. Assert failure.

    # Register User 1
    resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json={
            "email": user1_email,
            "password": user1_password,
            "full_name": user1_full_name,
        },
    )
    assert resp.status_code == 200, f"User 1 signup failed: {resp.text}"
    user1_data = resp.json()
    user1_id = user1_data["id"]

    # Register User 2
    resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json={
            "email": user2_email,
            "password": user2_password,
            "full_name": user2_full_name,
        },
    )
    assert resp.status_code == 200, f"User 2 signup failed: {resp.text}"
    user2_data = resp.json()
    user2_id = user2_data["id"]

    # Login as User 1
    token1 = get_token(user1_email, user1_password)
    
    # Login as User 2
    token2 = get_token(user2_email, user2_password)

    # User 1 creates an item
    item_title = f"Item_{suffix}"
    item = create_item(token1, item_title, "Test item")
    item_id = item["id"]
    
    # Verify item owner is User 1
    assert item["owner_id"] == user1_id, "Item owner should be User 1"

    # User 2 attempts to update User 1's item
    update_payload = {
        "title": f"Updated_Item_{suffix}",
        "description": "Updated by User 2"
    }
    
    resp = requests.put(
        f"{BASE_URL}/api/v1/items/{item_id}",
        headers={"Authorization": f"Bearer {token2}"},
        json=update_payload,
    )

    # The requirement is: "Verify a user cannot update another user's item."
    # This implies the update should fail.
    # Common status codes for forbidden access are 403 (Forbidden) or 404 (Not Found, to hide existence).
    # We assert that the request was NOT successful (2xx).
    assert resp.status_code >= 400, f"Expected an error status code, but got {resp.status_code}: {resp.text}"
    
    # Specifically, it should not be 200.
    assert resp.status_code != 200, "User 2 should not be able to update User 1's item successfully"
