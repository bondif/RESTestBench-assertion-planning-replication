import uuid

import pytest
import requests

BASE_URL = "http://localhost:3000/api"


def _register_user(username: str, email: str, password: str) -> dict:
    """Register a new user and return the JSON response."""
    payload = {
        "user": {
            "username": username,
            "email": email,
            "password": password,
        }
    }
    resp = requests.post(f"{BASE_URL}/users", json=payload)
    # Structural precondition: registration must succeed and return JSON.
    resp.raise_for_status()
    return resp.json()


def _login_user(email: str, password: str) -> str:
    """Log in and return the JWT token."""
    payload = {
        "user": {
            "email": email,
            "password": password,
        }
    }
    resp = requests.post(f"{BASE_URL}/users/login", json=payload)
    # Structural precondition: login must succeed and return a token.
    resp.raise_for_status()
    data = resp.json()
    return data["user"]["token"]


def _update_current_user(token: str, updates: dict) -> dict:
    """Update the current user profile and return the JSON response."""
    headers = {"Authorization": f"Token {token}"}
    payload = {"user": updates}
    resp = requests.put(f"{BASE_URL}/user", json=payload, headers=headers)
    # Structural precondition: update must succeed and return JSON.
    resp.raise_for_status()
    return resp.json()


def test_user_profile_update_modifies_data_correctly():
    """
    Verify that updating a user profile changes the stored data.
    """
    # ----- Arrange ---------------------------------------------------------
    unique_id = uuid.uuid4().hex
    username = f"user_{unique_id}"
    email = f"{unique_id}@example.com"
    password = "Secret123!"

    # Register and log in to obtain an auth token.
    _register_user(username, email, password)
    token = _login_user(email, password)

    # New profile data to update.
    new_bio = "This is a new bio."
    new_image = "http://example.com/avatar.png"
    updates = {"bio": new_bio, "image": new_image}

    # ----- Act -------------------------------------------------------------
    updated_user = _update_current_user(token, updates)

    # ----- Assert ----------------------------------------------------------
    # The API should return the updated fields unchanged.
    assert updated_user.get("bio") == new_bio
    assert updated_user.get("image") == new_image
