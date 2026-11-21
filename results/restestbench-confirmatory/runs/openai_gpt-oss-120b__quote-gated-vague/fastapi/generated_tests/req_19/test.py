import pytest
import requests

BASE_URL = "http://localhost:8000"


def get_superuser_token():
    """Obtain an access token for the default superuser."""
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    payload = {
        "username": "admin@example.com",
        "password": "password123",
    }
    # The login endpoint expects form‑encoded data
    resp = requests.post(login_url, data=payload)
    assert resp.status_code == 200, "Failed to obtain superuser token"
    token_data = resp.json()
    assert "access_token" in token_data, "Token response missing 'access_token'"
    return token_data["access_token"]


def test_create_private_user_and_retrieve_by_id():
    # ------------------------------------------------------------------
    # 1. Authenticate as superuser to obtain a bearer token
    # ------------------------------------------------------------------
    token = get_superuser_token()
    auth_headers = {"Authorization": f"Bearer {token}"}

    # ------------------------------------------------------------------
    # 2. Create a private user (no auth required for this endpoint)
    # ------------------------------------------------------------------
    create_url = f"{BASE_URL}/api/v1/private/users/"
    new_user = {
        "email": "pollo@listo.com",
        "password": "password123",
        "full_name": "Pollo Listo",
    }
    create_resp = requests.post(create_url, json=new_user)
    assert create_resp.status_code == 200, "Private user creation failed"
    created_data = create_resp.json()
    # Structural checks – ensure the response contains an identifier
    assert isinstance(created_data, dict), "Creation response is not a JSON object"
    assert "id" in created_data, "Created user response missing 'id'"
    user_id = created_data["id"]
    assert isinstance(user_id, str) and user_id, "Invalid 'id' value in creation response"

    # ------------------------------------------------------------------
    # 3. Retrieve the newly created user by ID (requires auth)
    # ------------------------------------------------------------------
    retrieve_url = f"{BASE_URL}/api/v1/users/{user_id}"
    retrieve_resp = requests.get(retrieve_url, headers=auth_headers)
    assert retrieve_resp.status_code == 200, "Failed to retrieve user by ID"
    retrieved_data = retrieve_resp.json()
    # Structural checks – ensure the retrieved payload includes expected keys
    assert isinstance(retrieved_data, dict), "Retrieve response is not a JSON object"
    assert "id" in retrieved_data, "Retrieved user missing 'id'"
    assert retrieved_data["id"] == user_id, "Retrieved user ID does not match created ID"
    assert "email" in retrieved_data, "Retrieved user missing 'email'"
