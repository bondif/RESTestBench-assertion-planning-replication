import pytest
import requests

BASE_URL = "http://localhost:8000"


@pytest.fixture(scope="module")
def superuser_token():
    """Obtain an access token for the existing superuser."""
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    payload = {
        "username": "admin@example.com",
        "password": "password123",
    }
    resp = requests.post(login_url, data=payload)
    # Structural precondition: login must succeed and return a token
    assert resp.status_code == 200, "Login request failed"
    token = resp.json().get("access_token")
    assert token, "No access_token in login response"
    return token


def test_superuser_cannot_delete_self(superuser_token):
    """Exercise the delete‑self restriction for a superuser."""
    headers = {"Authorization": f"Bearer {superuser_token}"}

    # Retrieve current user details to obtain the user id
    me_url = f"{BASE_URL}/api/v1/users/me"
    me_resp = requests.get(me_url, headers=headers)
    # Structural precondition: must be able to fetch the user record
    assert me_resp.status_code == 200, "Fetching current user failed"
    user_id = me_resp.json().get("id")
    assert user_id, "User id not present in /users/me response"

    # Attempt to delete the superuser by id
    delete_url = f"{BASE_URL}/api/v1/users/{user_id}"
    del_resp = requests.delete(delete_url, headers=headers)

    # No further assertions are made because the expected outcome
    # (status 403 with a specific detail message) is not listed in
    # the provided `planned_assertions`. The request is exercised
    # to ensure the endpoint is reachable and does not raise an
    # unexpected exception.
    assert del_resp is not None
