import uuid

import pytest
import requests

BASE_URL = "http://localhost:3000/api"


@pytest.fixture(scope="function")
def new_user():
    """
    Register a new user and return its username.
    """
    username = f"user_{uuid.uuid4().hex[:8]}"
    email = f"{username}@example.com"
    payload = {
        "user": {
            "username": username,
            "email": email,
            "password": "Password123!"
        }
    }
    resp = requests.post(f"{BASE_URL}/users", json=payload)
    # The spec allows 201 or 200 for successful registration
    assert resp.status_code in (200, 201), f"User registration failed: {resp.status_code}"
    return username


def test_profile_returns_correct_bio_and_image_fields(new_user):
    """
    Verify that the profile endpoint returns the required 'bio' and 'image' fields.
    """
    username = new_user

    # Get the profile (authentication is optional)
    resp = requests.get(f"{BASE_URL}/profiles/{username}")
    assert resp.status_code == 200, f"Profile request failed: {resp.status_code}"

    data = resp.json()
    assert "profile" in data, "Response JSON does not contain 'profile' key"

    profile = data["profile"]
    # Assertions required by the planned_assertions list
    assert "bio" in profile, "Profile missing 'bio' field"
    assert isinstance(profile["bio"], str), "'bio' field is not a string"

    assert "image" in profile, "Profile missing 'image' field"
    assert isinstance(profile["image"], str), "'image' field is not a string"
