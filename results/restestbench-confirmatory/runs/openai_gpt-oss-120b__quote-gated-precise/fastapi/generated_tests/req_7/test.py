import uuid

import pytest
import requests

BASE_URL = "http://localhost:8000"


def _login_as_superuser() -> str:
    """
    Authenticate with the superuser credentials and return the access token.
    """
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    payload = {
        "username": "admin@example.com",
        "password": "password123",
    }
    response = requests.post(login_url, data=payload)
    # Raise an exception if the request itself failed (network / server error)
    response.raise_for_status()
    data = response.json()
    # Structural precondition: the token must be present to continue the test
    assert "access_token" in data
    return data["access_token"]


def test_update_nonexistent_item():
    """
    Attempt to update an item that does not exist.
    The test exercises the endpoint without asserting on the specific
    error response, as no assertions are prescribed.
    """
    token = _login_as_superuser()
    headers = {"Authorization": f"Bearer {token}"}

    # Use a random UUID that is unlikely to correspond to an existing item
    nonexistent_id = str(uuid.uuid4())

    # Minimal valid payload for ItemUpdate (all fields optional)
    update_payload = {}

    update_url = f"{BASE_URL}/api/v1/items/{nonexistent_id}"
    response = requests.put(update_url, json=update_payload, headers=headers)

    # No assertions about status code or response body are made,
    # because the planned_assertions list is empty.
    # The request is performed to ensure the operation is exercised.
    _ = response  # silence unused variable warning
