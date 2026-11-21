import uuid

import pytest
import requests

BASE_URL = "http://localhost:8000"


def _register_user(email: str, password: str) -> None:
    """Create a new user via the public signup endpoint."""
    resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json={"email": email, "password": password, "full_name": "Test User"},
    )
    # The signup endpoint should succeed (200). No further assertions needed for the test scenario.
    resp.raise_for_status()


def _login(email: str, password: str) -> str:
    """Obtain an access token using the OAuth2 password flow."""
    resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={"username": email, "password": password},
    )
    resp.raise_for_status()
    return resp.json()["access_token"]


@pytest.mark.parametrize(
    "endpoint, payload",
    [
        (
            "/api/v1/users/me/password",
            {"current_password": "Password123", "new_password": "short7"},
        ),
        (
            "/api/v1/reset-password/",
            {"token": "dummy-token", "new_password": "short7"},
        ),
    ],
)
def test_password_update_rejects_too_short_new_password(endpoint, payload):
    """
    Verify that providing a new_password of exactly 7 characters results in a 422
    Validation Error for both the authenticated password‑change endpoint and the
    public reset‑password endpoint.
    """
    # ----- Arrange ---------------------------------------------------------
    # Create a unique user for the test run.
    email = f"test-{uuid.uuid4()}@example.com"
    original_password = "Password123"  # meets the API's minLength of 8

    _register_user(email, original_password)
    token = _login(email, original_password)

    headers = {"Authorization": f"Bearer {token}"}

    # ----- Act -------------------------------------------------------------
    url = f"{BASE_URL}{endpoint}"
    # The reset‑password endpoint does not require authentication, but sending the
    # Authorization header does not hurt and keeps the request shape uniform.
    resp = requests.request(
        method="PATCH" if endpoint.startswith("/api/v1/users/me/password") else "POST",
        url=url,
        json=payload,
        headers=headers,
    )

    # ----- Assert -----------------------------------------------------------
    # The API should reject the request with a 422 Validation Error because the
    # new_password is shorter than the required 8 characters.
    assert resp.status_code == 422
