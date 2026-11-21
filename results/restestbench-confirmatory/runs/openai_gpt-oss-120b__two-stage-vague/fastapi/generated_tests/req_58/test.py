import pytest
import requests

BASE_URL = "http://localhost:8000"


def _create_user() -> dict:
    """Create a new user via the public signup endpoint."""
    payload = {
        "email": "testuser@example.com",
        "password": "StrongPwd123!",
        "full_name": "Test User",
    }
    resp = requests.post(f"{BASE_URL}/api/v1/users/signup", json=payload)
    # Pre‑condition: signup must succeed before we can continue.
    assert resp.status_code == 200, f"Signup failed: {resp.status_code} {resp.text}"
    return resp.json()


def _login(username: str, password: str) -> str:
    """Obtain an OAuth2 access token."""
    data = {"username": username, "password": password}
    resp = requests.post(f"{BASE_URL}/api/v1/login/access-token", data=data)
    # Pre‑condition: login must succeed to exercise authenticated endpoints.
    assert resp.status_code == 200, f"Login failed: {resp.status_code} {resp.text}"
    return resp.json()["access_token"]


@pytest.mark.parametrize(
    "endpoint, url_template",
    [
        ("me", f"{BASE_URL}/api/v1/users/me"),
        ("by_id", f"{BASE_URL}/api/v1/users/{{user_id}}"),
    ],
)
def test_update_user_invalid_email(endpoint: str, url_template: str):
    """
    PATCH /api/v1/users/me and PATCH /api/v1/users/{user_id}
    with an invalid email format (e.g., \"invalid@\") should return a 422 Validation Error.
    """
    # Arrange: create a user and obtain an access token.
    user = _create_user()
    token = _login(user["email"], "StrongPwd123!")
    headers = {"Authorization": f"Bearer {token}"}

    # Act: attempt to update the email to an invalid value.
    invalid_payload = {"email": "invalid@"}
    if endpoint == "me":
        url = url_template
    else:  # endpoint == "by_id"
        url = url_template.format(user_id=user["id"])

    resp = requests.patch(url, json=invalid_payload, headers=headers)

    # Assert: the API must reject the request with HTTP 422.
    assert resp.status_code == 422, f"Expected 422, got {resp.status_code}"
