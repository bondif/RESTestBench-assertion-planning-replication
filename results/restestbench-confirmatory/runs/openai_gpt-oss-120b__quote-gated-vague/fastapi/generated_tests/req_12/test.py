import pytest
import requests


@pytest.mark.parametrize(
    "username,password",
    [("admin@example.com", "password123")],
)
def test_login_returns_access_token(username: str, password: str) -> None:
    """
    Confirm that login works for the provided credentials and returns a valid access token.
    """
    url = "http://localhost:8000/api/v1/login/access-token"
    payload = {
        "grant_type": "password",
        "username": username,
        "password": password,
        "scope": "",
    }

    response = requests.post(url, data=payload)

    # The login should succeed (HTTP 200)
    assert response.status_code == 200, f"Expected 200 OK, got {response.status_code}"

    # The response must contain an access token
    json_body = response.json()
    assert "access_token" in json_body, "Response JSON should contain 'access_token'"

    access_token = json_body["access_token"]
    # The access token should be a non‑empty string
    assert isinstance(access_token, str) and access_token, "access_token must be a non‑empty string"
