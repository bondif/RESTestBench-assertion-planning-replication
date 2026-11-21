import pytest
import requests

BASE_URL = "http://localhost:8000"


def get_admin_token():
    """Obtain an access token for the admin user."""
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    payload = {
        "grant_type": "password",
        "username": "admin@example.com",
        "password": "password123",
    }
    response = requests.post(login_url, data=payload)
    # Assume the response contains a JSON body with an access_token field.
    return response.json()["access_token"]


def create_item(token):
    """Create a new item and return its identifier."""
    url = f"{BASE_URL}/api/v1/items/"
    headers = {"Authorization": f"Bearer {token}"}
    payload = {"title": "test item"}
    response = requests.post(url, json=payload, headers=headers)
    return response.json()["id"]


def delete_item(token, item_id):
    """Delete the specified item."""
    url = f"{BASE_URL}/api/v1/items/{item_id}"
    headers = {"Authorization": f"Bearer {token}"}
    requests.delete(url, headers=headers)


def test_admin_can_delete_item():
    """Exercise the delete‑item endpoint as an admin user."""
    token = get_admin_token()
    item_id = create_item(token)
    delete_item(token, item_id)
