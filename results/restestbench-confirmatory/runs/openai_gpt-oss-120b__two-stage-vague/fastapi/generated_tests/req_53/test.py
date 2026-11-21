import pytest
import requests

BASE_URL = "http://localhost:8000"


def get_access_token(username: str, password: str) -> str:
    """
    Helper to obtain an OAuth2 access token using the password grant.
    """
    token_url = f"{BASE_URL}/api/v1/login/access-token"
    data = {
        "grant_type": "password",
        "username": username,
        "password": password,
        "scope": "",
    }
    resp = requests.post(token_url, data=data)
    # Pre‑condition: token request must succeed for the test to be meaningful
    assert resp.status_code == 200, f"Unable to obtain token, got {resp.status_code}"
    token_json = resp.json()
    assert "access_token" in token_json, "Token response missing 'access_token'"
    return token_json["access_token"]


def test_create_item_empty_title_is_rejected():
    """
    Item creation should reject an empty title.
    Expected outcome (per planned assertions):
        POST /api/v1/items/ with title='' returns 422 Unprocessable Entity.
    """
    # ---- Arrange -----------------------------------------------------------
    # Replace these credentials with valid ones for the test environment.
    username = "test@example.com"
    password = "testpassword"

    access_token = get_access_token(username, password)
    headers = {"Authorization": f"Bearer {access_token}"}

    create_item_url = f"{BASE_URL}/api/v1/items/"
    payload = {
        "title": "",               # empty title – should trigger validation error
        "description": "some description"
    }

    # ---- Act ---------------------------------------------------------------
    response = requests.post(create_item_url, json=payload, headers=headers)

    # ---- Assert ------------------------------------------------------------
    # Planned assertion: creation with empty title is rejected with 422.
    assert response.status_code == 422, (
        f"Expected 422 Unprocessable Entity, got {response.status_code}"
    )
