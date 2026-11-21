import uuid

import pytest
import requests

BASE_URL = "http://localhost:8000"
LOGIN_URL = f"{BASE_URL}/api/v1/login/access-token"
DELETE_ITEM_URL = f"{BASE_URL}/api/v1/items/{{item_id}}"

ADMIN_EMAIL = "admin@example.com"
ADMIN_PASSWORD = "password123"


def get_admin_token() -> str:
    """Obtain an access token for the admin user."""
    payload = {
        "grant_type": "password",
        "username": ADMIN_EMAIL,
        "password": ADMIN_PASSWORD,
    }
    response = requests.post(LOGIN_URL, data=payload)
    response.raise_for_status()
    return response.json()["access_token"]


def test_delete_nonexistent_item():
    """Exercise the DELETE /items/{id} endpoint with an ID that does not exist."""
    token = get_admin_token()
    headers = {"Authorization": f"Bearer {token}"}

    # Use a UUID that is extremely unlikely to exist in the database.
    nonexistent_id = str(uuid.UUID(int=0))

    # Perform the delete request.
    response = requests.delete(
        DELETE_ITEM_URL.format(item_id=nonexistent_id),
        headers=headers,
    )

    # No assertions are made per the empty `planned_assertions` list.
    # The test simply ensures the request can be made without raising an exception.
    # Optionally, you could inspect the response manually during debugging:
    # print(response.status_code, response.text)
