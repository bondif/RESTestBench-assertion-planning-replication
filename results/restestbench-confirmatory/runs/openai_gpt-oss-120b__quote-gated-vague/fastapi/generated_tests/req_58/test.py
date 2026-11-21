import uuid

import pytest
import requests

BASE_URL = "http://localhost:8000"


def _register_user(email: str, password: str, full_name: str) -> dict:
    """Create a new user via the public signup endpoint."""
    resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json={"email": email, "password": password, "full_name": full_name},
    )
    resp.raise_for_status()
    return resp.json()


def _login(email: str, password: str) -> str:
    """Obtain an access token using the password‑grant flow."""
    resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={"username": email, "password": password},
    )
    resp.raise_for_status()
    return resp.json()["access_token"]


@pytest.mark.parametrize(
    "invalid_email",
    ["invalid@"],  # the specific invalid email required by the requirement
)
def test_update_user_profile_rejects_invalid_email(invalid_email):
    # ----- Arrange ---------------------------------------------------------
    # Create a unique user for the test run
    unique_id = uuid.uuid4().hex
    email = f"user_{unique_id}@example.com"
    password = "StrongPass123!"
    full_name = "Test User"

    _register_user(email=email, password=password, full_name=full_name)
    token = _login(email=email, password=password)

    headers = {"Authorization": f"Bearer {token}"}

    # ----- Act -------------------------------------------------------------
    resp = requests.patch(
        f"{BASE_URL}/api/v1/users/me",
        json={"email": invalid_email},
        headers=headers,
    )

    # ----- Assert -----------------------------------------------------------
    # The API must reject the invalid email format (planned assertion)
    assert resp.status_code == 422
