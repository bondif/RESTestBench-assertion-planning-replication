```python
import uuid

import pytest
import requests

BASE_URL = "http://localhost:8000"


def _register_user(email: str, password: str, full_name: str) -> requests.Response:
    """Register a new user via the public signup endpoint."""
    url = f"{BASE_URL}/api/v1/users/signup"
    payload = {
        "email": email,
        "password": password,
        "full_name": full_name,
    }
    return requests.post(url, json=payload)


def _login_user(email: str, password: str) -> str:
    """Log in a user and return the access token."""
    url = f"{BASE_URL}/api/v1/login/access-token"
    data = {
        "username": email,
        "password": password,
    }
    resp = requests.post(url, data=data)
    token_data = resp.json()
    # Structural precondition: the token must be present for subsequent calls.
    assert "access_token" in token_data
    return token_data["access_token"]


def _create_item(token: str, title: str, description: str | None = None) -> dict:
    """Create an item owned by the user identified by the token."""
    url = f"{BASE_URL}/api/v1/items/"
    headers = {"Authorization": f"Bearer {token}"}
    payload = {"title": title}
    if description is not None:
        payload["description"] = description
    resp = requests.post(url, json=payload, headers=headers)
    item_data = resp.json()
    # Structural precondition: the created item must contain an id.
    assert "id" in item_data
    return item_data


def _update_item(token: str, item_id: str, title: str) -> requests.Response:
    """Attempt to update an item using the provided token."""
    url = f"{BASE_URL}/api/v1/items/{item_id}"
    headers = {"Authorization": f"Bearer {token}"}
    payload = {"title": title}
    return requests.put(url, json=payload, headers=headers)


@pytest.mark.integration
def test_update_item_with_different_user_token():
    # ----- First user -------------------------------------------------------
    email1 = f"user1_{uuid.uuid4()}@example.com"
    password = "Password123!"
    full_name1 = "First User"

    # Register and log in first user
    reg_resp1 = _register_user(email1, password, full_name1)
    assert reg_resp1.status_code == 200  # registration must succeed
    token1 = _login_user(email1, password)

    # Create an item owned by the first user
    item = _create_item(token1, title="First Item")
    item_id = item["id"]

    # ----- Second user ------------------------------------------------------
    email2 = f"user2_{uuid.uuid4()}@example.com"
    full_name2 = "Second User"

    # Register and log in second user
    reg_resp2 = _register_user(email2, password, full_name2)
    assert reg_resp2.status_code == 200  # registration must succeed
    token2 = _login_user(email2, password
