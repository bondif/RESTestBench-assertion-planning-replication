import pytest
import requests

BASE_URL = "http://localhost:8000"

# These credentials should correspond to a user that exists in the test environment.
TEST_EMAIL = "test@example.com"
TEST_PASSWORD = "testpassword"


def get_access_token():
    """Obtain an OAuth2 access token using the password grant."""
    token_url = f"{BASE_URL}/api/v1/login/access-token"
    payload = {
        "grant_type": "password",
        "username": TEST_EMAIL,
        "password": TEST_PASSWORD,
    }
    resp = requests.post(token_url, data=payload)
    resp.raise_for_status()
    return resp.json()["access_token"]


def get_current_user(token: str):
    """Fetch the authenticated user's representation via the /me endpoint."""
    me_url = f"{BASE_URL}/api/v1/users/me"
    headers = {"Authorization": f"Bearer {token}"}
    resp = requests.get(me_url, headers=headers)
    resp.raise_for_status()
    return resp.json()


def get_user_by_id(user_id: str, token: str):
    """Fetch a user by UUID."""
    url = f"{BASE_URL}/api/v1/users/{user_id}"
    headers = {"Authorization": f"Bearer {token}"}
    return requests.get(url, headers=headers)


def test_user_can_retrieve_himself_by_id():
    # Arrange: obtain a valid token and the current user's data
    token = get_access_token()
    current_user = get_current_user(token)

    user_id = current_user["id"]
    user_email = current_user["email"]

    # Act: request the same user via the /users/{user_id} endpoint
    response = get_user_by_id(user_id, token)

    # Assert: HTTP 200
    assert response.status_code == 200, f"Expected 200, got {response.status_code}"

    data = response.json()

    # Assert: response contains at least 'id' and 'email'
    assert "id" in data, "Response JSON missing 'id' field"
    assert "email" in data, "Response JSON missing 'email' field"

    # Assert: the 'id' matches the path parameter
    assert data["id"] == user_id, "Returned id does not match requested user_id"

    # Assert: the 'email' matches the authenticated user's email
    assert data["email"] == user_email, "Returned email does not match authenticated user's email"
