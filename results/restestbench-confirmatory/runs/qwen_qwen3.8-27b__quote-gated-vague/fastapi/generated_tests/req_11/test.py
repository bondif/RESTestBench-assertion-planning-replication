import uuid
import requests
import pytest

BASE_URL = "http://localhost:8000"


def _register_user(email: str, password: str, full_name: str) -> dict:
    resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json={"email": email, "password": password, "full_name": full_name},
    )
    assert resp.status_code == 200, f"Failed to register user: {resp.text}"
    return resp.json()


def _login(username: str, password: str) -> str:
    resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={"username": username, "password": password},
    )
    assert resp.status_code == 200, f"Failed to login: {resp.text}"
    return resp.json()["access_token"]


def test_second_user_cannot_delete_item_created_by_other_user():
    unique = uuid.uuid4().hex[:8]
    email1 = f"user1_{unique}@example.com"
    email2 = f"user2_{unique}@example.com"
    password = "Str0ngPass123!"

    # Register two users
    user1 = _register_user(email1, password, "User One")
    user2 = _register_user(email2, password, "User Two")

    # Login as user1 and create an item
    token1 = _login(email1, password)
    headers1 = {"Authorization": f"Bearer {token1}"}
    item_payload = {"title": f"Item {unique}", "description": "Test item"}
    resp = requests.post(f"{BASE_URL}/api/v1/items/", json=item_payload, headers=headers1)
    assert resp.status_code == 200, f"Failed to create item: {resp.text}"
    item = resp.json()
    item_id = item["id"]

    # Login as user2 and attempt to delete user1's item
    token2 = _login(email2, password)
    headers2 = {"Authorization": f"Bearer {token2}"}
    delete_resp = requests.delete(f"{BASE_URL}/api/v1/items/{item_id}", headers=headers2)

    # The second user should be prevented from deleting the item
    assert delete_resp.status_code != 200, "Second user was able to delete an item created by another user"
