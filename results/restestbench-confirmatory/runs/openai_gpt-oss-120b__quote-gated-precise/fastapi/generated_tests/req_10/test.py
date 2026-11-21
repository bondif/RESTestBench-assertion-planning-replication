import pytest
import requests

BASE_URL = "http://localhost:8000"
LOGIN_URL = f"{BASE_URL}/api/v1/login/access-token"
DELETE_ITEM_URL_TEMPLATE = f"{BASE_URL}/api/v1/items/{{item_id}}"

# Superuser credentials as specified in the requirement
SUPERUSER_EMAIL = "admin@example.com"
SUPERUSER_PASSWORD = "password123"

# A UUID that (presumably) does not exist in the database
NON_EXISTENT_ITEM_ID = "00000000-0000-0000-0000-000000000000"


def get_superuser_token() -> str:
    """
    Authenticate as the superuser and return the access token.
    """
    payload = {
        "username": SUPERUSER_EMAIL,
        "password": SUPERUSER_PASSWORD,
        # The schema allows an optional grant_type; using the default "password"
        "grant_type": "password",
    }
    response = requests.post(LOGIN_URL, data=payload)
    response.raise_for_status()
    return response.json()["access_token"]


def test_delete_nonexistent_item_as_superuser():
    """
    Attempt to delete a non‑existent item using superuser authentication.
    Verify that the API returns a 404 status and the expected error detail.
    """
    token = get_superuser_token()
    headers = {"Authorization": f"Bearer {token}"}

    delete_url = DELETE_ITEM_URL_TEMPLATE.format(item_id=NON_EXISTENT_ITEM_ID)
    response = requests.delete(delete_url, headers=headers)

    # Planned assertions
    assert response.status_code == 404, "Expected status code 404 for non‑existent item"
    json_body = response.json()
    assert json_body.get("detail") == "Item not found", "Expected detail message 'Item not found'"
