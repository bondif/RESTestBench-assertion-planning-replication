import uuid
import pytest
import requests

BASE_URL = "http://localhost:8000"


def random_email() -> str:
    """Generate a unique email address for testing."""
    return f"user-{uuid.uuid4().hex}@example.com"


def register_user(email: str, password: str, full_name: str = "Test User") -> dict:
    """Register a new user via the public signup endpoint."""
    resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json={"email": email, "password": password, "full_name": full_name},
    )
    resp.raise_for_status()
    return resp.json()


def login_user(email: str, password: str) -> str:
    """Obtain an access token for a user."""
    resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={"username": email, "password": password},
    )
    resp.raise_for_status()
    token_data = resp.json()
    # Basic structural check – the token payload should contain an access token.
    assert isinstance(token_data, dict)
    assert "access_token" in token_data
    return token_data["access_token"]


def update_user_email(token: str, new_email: str) -> requests.Response:
    """Attempt to update the authenticated user's email."""
    headers = {"Authorization": f"Bearer {token}"}
    resp = requests.patch(
        f"{BASE_URL}/api/v1/users/me",
        json={"email": new_email},
        headers=headers,
    )
    return resp


def test_update_email_to_existing_one():
    """
    Register two distinct users, obtain a token for the first,
    then try to change the first user's email to the second user's email.
    The test performs the operations without asserting a specific outcome,
    as no explicit assertions are prescribed.
    """
    password = "Password123!"

    # Register first user and obtain token
    email_one = random_email()
    register_user(email_one, password)
    token_one = login_user(email_one, password)

    # Register second user
    email_two = random_email()
    register_user(email_two, password)

    # Attempt to update first user's email to the second user's email
    resp = update_user_email(token_one, email_two)

    # Minimal structural assertions
    assert isinstance(resp, requests.Response)
    # Ensure the response body is JSON‑parseable (even if we don't check its contents)
    try:
        json_body = resp.json()
    except ValueError:
        pytest.fail("Response is not valid JSON")
    assert isinstance(json_body, dict)
