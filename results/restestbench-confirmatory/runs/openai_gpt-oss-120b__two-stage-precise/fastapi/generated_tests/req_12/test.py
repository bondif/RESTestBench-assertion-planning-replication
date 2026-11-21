import pytest
import requests

BASE_URL = "http://localhost:8000"


@pytest.fixture(scope="module")
def access_token():
    """Obtain an access token using the superuser credentials."""
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    payload = {
        "username": "admin@example.com",
        "password": "password123",
    }
    response = requests.post(login_url, data=payload)
    # No explicit assertions per the empty planned_assertions list.
    return response.json().get("access_token")


def test_login_and_access_protected_endpoint(access_token):
    """Exercise login and a protected endpoint without asserting on outcomes."""
    # Use the token to call the protected endpoint.
    me_url = f"{BASE_URL}/api/v1/users/me"
    headers = {"Authorization": f"Bearer {access_token}"}
    requests.get(me_url, headers=headers)
    # No assertions are made; the test passes if the calls complete without raising.
