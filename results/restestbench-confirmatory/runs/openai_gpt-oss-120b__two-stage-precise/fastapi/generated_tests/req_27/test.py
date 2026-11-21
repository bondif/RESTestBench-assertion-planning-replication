import uuid
import random
import string

import pytest
import requests

BASE_URL = "http://localhost:8000"


def random_email() -> str:
    return f"user_{uuid.uuid4().hex}@example.com"


def random_password(length: int = 10) -> str:
    # lowercase alphanumeric password (min length 8 as per schema)
    chars = string.ascii_lowercase + string.digits
    return "".join(random.choice(chars) for _ in range(length))


@pytest.mark.parametrize("signup_payload", [{}])
def test_normal_user_cannot_create_user(signup_payload):
    # 1. Register a new normal user
    email = random_email()
    password = random_password()
    signup_data = {
        "email": email,
        "password": password,
        # optional full_name can be omitted
    }
    signup_resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json=signup_data,
    )
    # Assertion 1: signup returns 200 and a UserPublic object
    assert signup_resp.status_code == 200, f"Signup failed: {signup_resp.text}"
    signup_json = signup_resp.json()
    assert "email" in signup_json, "UserPublic should contain 'email'"
    assert "id" in signup_json, "UserPublic should contain 'id'"

    # 2. Obtain an access token for the newly created user
    token_resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={"username": email, "password": password},
    )
    # Assertion 2: login returns 200 and a Token object with access_token
    assert token_resp.status_code == 200, f"Login failed: {token_resp.text}"
    token_json = token_resp.json()
    assert "access_token" in token_json, "Token response should contain 'access_token'"
    access_token = token_json["access_token"]

    # 3. Attempt to create another user using the normal user's token
    new_user_email = random_email()
    new_user_password = random_password()
    create_user_data = {
        "email": new_user_email,
        "password": new_user_password,
    }
    create_resp = requests.post(
        f"{BASE_URL}/api/v1/users/",
        json=create_user_data,
        headers={"Authorization": f"Bearer {access_token}"},
    )
    # Assertion 3: normal user receives 403 Forbidden when creating a user
    assert create_resp.status_code == 403, (
        f"Expected 403 Forbidden, got {create_resp.status_code}: {create_resp.text}"
    )
