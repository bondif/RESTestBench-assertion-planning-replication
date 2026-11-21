import pytest
import requests

BASE_URL = "http://localhost:8000"


def get_superuser_token() -> str:
    """
    Authenticate as the superuser and return the access token.
    """
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    payload = {
        "username": "admin@example.com",
        "password": "password123",
    }
    # The endpoint expects form‑encoded data
    response = requests.post(login_url, data=payload)
    response.raise_for_status()
    token_data = response.json()
    return token_data["access_token"]


def test_superuser_cannot_delete_self():
    """
    Verify that a superuser cannot delete their own account.
    Expected:
        - HTTP status code 403
        - JSON body contains {"detail": "Super users are not allowed to delete themselves"}
    """
    token = get_superuser_token()
    delete_url = f"{BASE_URL}/api/v1/users/me"
    headers = {"Authorization": f"Bearer {token}"}

    response = requests.delete(delete_url, headers=headers)

    # Planned assertions
    assert response.status_code == 403
    json_body = response.json()
    assert json_body.get("detail") == "Super users are not allowed to delete themselves"
