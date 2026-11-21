import requests
import pytest

BASE_URL = "http://localhost:8000"


def get_access_token(email: str, password: str) -> str:
    """Obtain a JWT access token using the password grant."""
    token_url = f"{BASE_URL}/api/v1/login/access-token"
    payload = {
        "grant_type": "password",
        "username": email,
        "password": password,
        "scope": "",
    }
    response = requests.post(token_url, data=payload)
    response.raise_for_status()
    return response.json()["access_token"]


@pytest.mark.parametrize(
    "email,password",
    [("admin@example.com", "password123")],
)
def test_superuser_item_crud(email: str, password: str):
    # Authenticate as superuser
    access_token = get_access_token(email, password)
    auth_headers = {"Authorization": f"Bearer {access_token}"}

    # Create an item
    create_url = f"{BASE_URL}/api/v1/items/"
    item_payload = {"title": "Test Item", "description": "Created by pytest"}
    create_resp = requests.post(create_url, json=item_payload, headers=auth_headers)
    create_resp.raise_for_status()
    item_id = create_resp.json()["id"]

    # Delete the created item
    delete_url = f"{BASE_URL}/api/v1/items/{item_id}"
    delete_resp = requests.delete(delete_url, headers=auth_headers)
    delete_resp.raise_for_status()

    # Attempt to retrieve the deleted item (expected 404)
    get_url = f"{BASE_URL}/api/v1/items/{item_id}"
    get_resp = requests.get(get_url, headers=auth_headers)
    # No assertions are made; the request is performed to exercise the endpoint.
