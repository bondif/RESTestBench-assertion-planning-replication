import uuid

import pytest
import requests

BASE_URL = "http://localhost:8000"


def random_email() -> str:
    return f"user-{uuid.uuid4().hex}@example.com"


def register_user(email: str, password: str = "StrongPass123!", full_name: str = "Test User"):
    """Register a new user via the public signup endpoint."""
    resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json={"email": email, "password": password, "full_name": full_name},
    )
    # basic sanity check – the test cannot continue without a successful registration
    assert resp.status_code == 200, f"registration failed for {email}"
    return resp.json()


def login_user(email: str, password: str = "StrongPass123!"):
    """Obtain an access token using the OAuth2 password flow."""
    resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={"username": email, "password": password},
    )
    assert resp.status_code == 200, f"login failed for {email}"
    token = resp.json().get("access_token")
    assert token, "access token missing in login response"
    return token


@pytest.mark.parametrize("dummy", [None])  # forces pytest to treat this as a test function
def test_update_email_to_existing_one(dummy):
    # 1. Register first user (the one we will authenticate)
    email_user1 = random_email()
    register_user(email_user1)

    # 2. Register second user (the email we will try to reuse)
    email_user2 = random_email()
    register_user(email_user2)

    # 3. Log in as the first user to obtain a JWT
    token = login_user(email_user1)

    # 4. Attempt to update the first user's email to the second user's email
    headers = {"Authorization": f"Bearer {token}"}
    update_payload = {"email": email_user2}
    resp = requests.patch(
        f"{BASE_URL}/api/v1/users/me",
        json=update_payload,
        headers=headers,
    )

    # Planned assertions ----------------------------------------------------
    # The response status is 409.
    assert resp.status_code == 409, f"expected 409, got {resp.status_code}"

    # The response body contains a JSON field "detail" with the expected value.
    json_body = resp.json()
    assert (
        json_body.get("detail") == "User with this email already exists"
    ), f'unexpected detail: {json_body.get("detail")}'
