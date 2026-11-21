import pytest
import requests

BASE_URL = "http://localhost:8000"


def get_superuser_token():
    """Obtain an access token for the default superuser."""
    token_url = f"{BASE_URL}/api/v1/login/access-token"
    data = {
        "grant_type": "password",
        "username": "admin@example.com",
        "password": "password123",
        "scope": "",
    }
    resp = requests.post(token_url, data=data)
    assert resp.status_code == 200, "Failed to obtain superuser token"
    token_data = resp.json()
    assert "access_token" in token_data, "Token response missing access_token"
    return token_data["access_token"]


def test_create_private_user_and_retrieve_by_id():
    # 1. Get superuser token (required for the GET /users/{user_id} endpoint)
    token = get_superuser_token()
    auth_headers = {"Authorization": f"Bearer {token}"}

    # 2. Create a private user
    create_url = f"{BASE_URL}/api/v1/private/users/"
    payload = {
        "email": "pollo@listo.com",
        "password": "password123",
        "full_name": "Pollo Listo",
    }
    create_resp = requests.post(create_url, json=payload)
    assert create_resp.status_code == 200, "Private user creation failed"
    created_user = create_resp.json()
    # Structural checks – ensure expected keys are present
    assert "id" in created_user, "Created user response missing id"
    assert "email" in created_user, "Created user response missing email"

    user_id = created_user["id"]

    # 3. Retrieve the user by ID
    get_url = f"{BASE_URL}/api/v1/users/{user_id}"
    get_resp = requests.get(get_url, headers=auth_headers)
    assert get_resp.status_code == 200, "Failed to retrieve user by ID"
    retrieved_user = get_resp.json()
    # Structural checks – ensure the response contains expected fields
    assert "id" in retrieved_user, "Retrieved user missing id"
    assert "email" in retrieved_user, "Retrieved user missing email"
    # Verify that the ID matches the one we created (minimal behavioral check)
    assert retrieved_user["id"] == user_id, "Retrieved user ID does not match created user ID"
