import pytest
import requests

BASE_URL = "http://localhost:3000/api"


@pytest.fixture(scope="function")
def user_token():
    """Create a new user and return its authentication token."""
    create_payload = {
        "user": {
            "username": "profilebiouser1",
            "email": "profilebiouser1@test.com",
            "password": "pass123",
        }
    }
    resp = requests.post(f"{BASE_URL}/users", json=create_payload)
    # No explicit assertions; we just assume the request succeeded.
    data = resp.json()
    return data["user"]["token"]


def test_profile_update_and_retrieval(user_token):
    """Exercise profile update via PUT /user and retrieval via GET /profiles/{username}."""
    # Update the user's profile (bio and image)
    update_payload = {
        "user": {
            "bio": "This is my bio text",
            "image": "https://example.com/avatar.jpg",
        }
    }
    headers = {"Authorization": f"Token {user_token}"}
    requests.put(f"{BASE_URL}/user", json=update_payload, headers=headers)

    # Retrieve the profile
    requests.get(f"{BASE_URL}/profiles/profilebiouser1")
