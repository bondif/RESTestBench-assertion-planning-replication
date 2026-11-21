import pytest
import requests

BASE_URL = "http://localhost:8000"


@pytest.fixture(scope="module")
def access_token():
    """Obtain an access token for the default superuser."""
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    payload = {
        "username": "admin@example.com",
        "password": "password123",
    }
    # The endpoint expects form‑encoded data
    resp = requests.post(login_url, data=payload)
    assert resp.status_code == 200, "Login request failed"
    token = resp.json().get("access_token")
    assert token, "Response does not contain an access_token"
    return token


def test_get_current_user_profile(access_token):
    """Exercise the \"me\" endpoint after authenticating as superuser."""
    me_url = f"{BASE_URL}/api/v1/users/me"
    headers = {"Authorization": f"Bearer {access_token}"}
    resp = requests.get(me_url, headers=headers)
    assert resp.status_code == 200, "\"me\" endpoint did not return 200"
