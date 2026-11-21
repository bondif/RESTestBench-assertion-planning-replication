import pytest
import requests

BASE_URL = "http://localhost:8000"
LOGIN_URL = f"{BASE_URL}/api/v1/login/access-token"
DELETE_ITEM_URL_TEMPLATE = f"{BASE_URL}/api/v1/items/{{item_id}}"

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


def test_delete_nonexistent_item_reports_not_found():
    token = get_admin_token()
    headers = {"Authorization": f"Bearer {token}"}

    # Use a UUID that is extremely unlikely to exist in the system.
    nonexistent_item_id = "00000000-0000-0000-0000-000000000000"
    delete_url = DELETE_ITEM_URL_TEMPLATE.format(item_id=nonexistent_item_id)

    response = requests.delete(delete_url, headers=headers)

    # The API is expected to report an error message "Item not found".
    json_body = response.json()
    assert json_body.get("message") == "Item not found"
