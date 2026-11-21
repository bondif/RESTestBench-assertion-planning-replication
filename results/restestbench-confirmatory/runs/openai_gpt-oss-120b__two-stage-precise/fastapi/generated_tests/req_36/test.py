import uuid

import pytest
import requests

BASE_URL = "http://localhost:8000"


def random_email() -> str:
    return f"user_{uuid.uuid4().hex}@example.com"


def random_password() -> str:
    # simple deterministic password meeting the schema requirements
    return "Password123!"


@pytest.mark.parametrize("full_name", ["Updated_full_name"])
def test_admin_updates_user(full_name):
    # 1. Register a new user
    signup_url = f"{BASE_URL}/api/v1/users/signup"
    email = random_email()
    password = random_password()
    signup_payload = {"email": email, "password": password}
    signup_resp = requests.post(signup_url, json=signup_payload)
    assert signup_resp.status_code == 200  # claim: signup returns HTTP 200
    signup_data = signup_resp.json()
    assert "id" in signup_data  # claim: response contains the newly created user's id
    assert signup_data.get("email") == email  # claim: response contains the newly created user's email

    user_id = signup_data["id"]

    # 2. Authenticate as superuser to obtain an access token
    token_url = f"{BASE_URL}/api/v1/login/access-token"
    token_payload = {
        "username": "admin@example.com",
        "password": "password123",
    }
    token_resp = requests.post(token_url, data=token_payload)
    assert token_resp.status_code == 200  # claim: login returns HTTP 200
    token_data = token_resp.json()
    assert "access_token" in token_data  # claim: response contains an access_token

    access_token = token_data["access_token"]
    auth_headers = {"Authorization": f"Bearer {access_token}"}

    # 3. Update the registered user using the superuser token
    update_url = f"{BASE_URL}/api/v1/users/{user_id}"
    update_payload = {"full_name": full_name}
    update_resp = requests.patch(update_url, json=update_payload, headers=auth_headers)
    assert update_resp.status_code == 200  # claim: PATCH returns HTTP 200
    update_data = update_resp.json()
    assert update_data.get("full_name") == full_name  # claim: response body contains full_name equal to the updated value

    # 4. Re-fetch the user to verify the update persisted
    get_url = f"{BASE_URL}/api/v1/users/{user_id}"
    get_resp = requests.get(get_url, headers=auth_headers)
    assert get_resp.status_code == 200  # claim: GET returns HTTP 200
    get_data = get_resp.json()
    assert get_data.get("full_name") == full_name  # claim: response body contains full_name equal to the updated value
