import pytest
import requests

BASE_URL = "http://localhost:8000"


@pytest.fixture
def login_token():
    """
    Log in with known credentials and return the access token.
    """
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    # These credentials should correspond to a valid user in the test environment.
    payload = {
        "username": "test@example.com",
        "password": "testpassword",
        "grant_type": "password",
    }
    response = requests.post(login_url, data=payload)
    # Assertion: the system should allow a user to log in.
    assert response.status_code == 200, f"Login failed with status {response.status_code}"
    json_body = response.json()
    assert "access_token" in json_body, "Login response missing access_token"
    return json_body["access_token"]


def test_read_nonexistent_item_returns_not_found(login_token):
    """
    After logging in, attempt to read a non‑existent item and verify a not‑found response.
    """
    # Use a UUID that is extremely unlikely to exist.
    nonexistent_item_id = "00000000-0000-0000-0000-000000000000"
    item_url = f"{BASE_URL}/api/v1/items/{nonexistent_item_id}"
    headers = {"Authorization": f"Bearer {login_token}"}

    response = requests.get(item_url, headers=headers)

    # Assertion: the response for reading a non‑existent item should be a not‑found error.
    assert response.status_code == 404, (
        f"Expected 404 Not Found for non‑existent item, got {response.status_code}"
    )
