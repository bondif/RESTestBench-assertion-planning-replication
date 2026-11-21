import re
import requests
import pytest

BASE_URL = "http://localhost:8000"
TOKEN_URL = f"{BASE_URL}/api/v1/login/access-token"
CREATE_PRIVATE_USER_URL = f"{BASE_URL}/api/v1/private/users/"
GET_USER_URL_TEMPLATE = f"{BASE_URL}/api/v1/users/{{user_id}}"

UUID_REGEX = re.compile(
    r"^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[1-5][0-9a-fA-F]{3}-"
    r"[89abAB][0-9a-fA-F]{3}-[0-9a-fA-F]{12}$"
)


def get_superuser_token():
    """Obtain an access token for the default superuser."""
    payload = {
        "username": "admin@example.com",
        "password": "password123",
    }
    resp = requests.post(TOKEN_URL, data=payload)
    assert resp.status_code == 200, f"Token request failed: {resp.text}"
    data = resp.json()
    assert "access_token" in data, "Missing access_token in token response"
    assert isinstance(data["access_token"], str), "access_token is not a string"
    return data["access_token"]


def test_create_private_user_and_retrieve_by_id():
    # 1. Authenticate as superuser
    token = get_superuser_token()
    auth_headers = {"Authorization": f"Bearer {token}"}

    # 2. Create a private user
    new_user = {
        "email": "pollo@listo.com",
        "password": "password123",
        "full_name": "Pollo Listo",
    }
    create_resp = requests.post(
        CREATE_PRIVATE_USER_URL, json=new_user, headers=auth_headers
    )
    assert create_resp.status_code == 200, f"Create user failed: {create_resp.text}"
    created = create_resp.json()
    # Expected fields
    for field in ("email", "id"):
        assert field in created, f"Missing field '{field}' in create response"
    assert created["email"] == new_user["email"]
    assert isinstance(created["id"], str) and UUID_REGEX.match(created["id"])
    # Optional fields
    assert created.get("full_name") == new_user["full_name"]
    assert created.get("is_active", True) is True
    assert created.get("is_superuser", False) is False

    user_id = created["id"]

    # 3. Retrieve the user by ID
    get_resp = requests.get(
        GET_USER_URL_TEMPLATE.format(user_id=user_id), headers=auth_headers
    )
    assert get_resp.status_code == 200, f"Get user failed: {get_resp.text}"
    fetched = get_resp.json()
    for field in ("email", "id"):
        assert field in fetched, f"Missing field '{field}' in get response"
    assert fetched["email"] == new_user["email"]
    assert fetched["id"] == user_id
    assert isinstance(fetched["id"], str) and UUID_REGEX.match(fetched["id"])
    # Verify optional fields match
    assert fetched.get("full_name") == new_user["full_name"]
    assert fetched.get("is_active", True) is True
    assert fetched.get("is_superuser", False) is False
