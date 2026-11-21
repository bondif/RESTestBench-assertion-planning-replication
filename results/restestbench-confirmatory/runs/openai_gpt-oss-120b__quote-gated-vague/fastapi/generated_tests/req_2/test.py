import uuid

import pytest
import requests

BASE_URL = "http://localhost:8000"


def _register_user(email: str, password: str) -> dict:
    """Register a new user via the public signup endpoint."""
    resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json={"email": email, "password": password},
    )
    resp.raise_for_status()
    return resp.json()  # returns UserPublic


def _login(email: str, password: str) -> str:
    """Obtain an OAuth2 access token."""
    resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={"username": email, "password": password},
    )
    resp.raise_for_status()
    token_data = resp.json()
    return token_data["access_token"]


def _create_item(token: str, title: str, description: str) -> dict:
    """Create an item using the authenticated endpoint."""
    headers = {"Authorization": f"Bearer {token}"}
    resp = requests.post(
        f"{BASE_URL}/api/v1/items/",
        json={"title": title, "description": description},
        headers=headers,
    )
    resp.raise_for_status()
    return resp.json()  # ItemPublic


def _get_item(token: str, item_id: str) -> dict:
    """Retrieve an item by its UUID."""
    headers = {"Authorization": f"Bearer {token}"}
    resp = requests.get(f"{BASE_URL}/api/v1/items/{item_id}", headers=headers)
    resp.raise_for_status()
    return resp.json()  # ItemPublic


@pytest.mark.integration
def test_create_and_retrieve_item():
    # ----- Arrange ---------------------------------------------------------
    # Use a unique email to avoid collisions with existing data.
    unique_email = f"test-{uuid.uuid4()}@example.com"
    password = "StrongPass123!"

    # Register and log in to obtain a token.
    _register_user(unique_email, password)
    token = _login(unique_email, password)

    # Item data to be created.
    title = "Test Item"
    description = "A description for the test item."

    # ----- Act -------------------------------------------------------------
    created_item = _create_item(token, title, description)
    retrieved_item = _get_item(token, created_item["id"])

    # ----- Assert ----------------------------------------------------------
    # The system can create an Item.
    assert created_item["title"] == title
    assert created_item["description"] == description
    assert "id" in created_item
    assert "owner_id" in created_item

    # The system can retrieve an Item.
    assert retrieved_item["id"] == created_item["id"]
    assert retrieved_item["owner_id"] == created_item["owner_id"]

    # The retrieved item matches the created item.
    assert retrieved_item["title"] == title
    assert retrieved_item["description"] == description
