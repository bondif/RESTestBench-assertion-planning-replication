import pytest
import requests

BASE_URL = "http://localhost:8000"
LOGIN_URL = f"{BASE_URL}/api/v1/login/access-token"
DELETE_ITEM_URL_TEMPLATE = f"{BASE_URL}/api/v1/items/{{item_id}}"

# Superuser credentials from the requirement
SUPERUSER_EMAIL = "admin@example.com"
SUPERUSER_PASSWORD = "password123"

# A UUID that (presumably) does not exist in the database
NON_EXISTENT_ITEM_ID = "00000000-0000-0000-0000-000000000000"


def get_superuser_token() -> str:
    """
    Authenticate as the superuser and return the access token.
    """
    payload = {
        "grant_type": "password",
        "username": SUPERUSER_EMAIL,
        "password": SUPERUSER_PASSWORD,
    }
    response = requests.post(LOGIN_URL, data=payload)
    # The test assumes successful authentication; any failure will raise.
    response.raise_for_status()
    return response.json()["access_token"]


def test_delete_nonexistent_item_as_superuser():
    """
    Verify that deleting a non‑existent item with superuser credentials
    returns a 404 status and the expected error detail.
    """
    token = get_superuser_token()
    headers = {"Authorization": f"Bearer {token}"}

    delete_url = DELETE_ITEM_URL_TEMPLATE.format(item_id=NON_EXISTENT_ITEM_ID)
    response = requests.delete(delete_url, headers=headers)

    # Assertion 1: status code is 404
    assert response.status_code == 404

    # Assertion 2: response body contains the expected detail message
    json_body = response.json()
    assert json_body.get("detail") == "Item not found"
