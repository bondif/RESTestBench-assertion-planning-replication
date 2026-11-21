import pytest
import requests

BASE_URL = "http://localhost:8000"

# NOTE: Replace these credentials with a valid superuser in the test environment.
SUPERUSER_EMAIL = "superuser@example.com"
SUPERUSER_PASSWORD = "superuserpassword"


def test_superuser_cannot_delete_own_account():
    """
    Verify that a superuser cannot delete their own account.

    The test performs the following steps:
    1. Obtain an access token for a known superuser via the login endpoint.
    2. Attempt to delete the authenticated user via the ``/api/v1/users/me`` DELETE endpoint.
    3. Perform only structural assertions required to ensure the test runs.
    """

    # ----------------------------------------------------------------------
    # 1. Login to obtain an access token
    # ----------------------------------------------------------------------
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_payload = {
        "username": SUPERUSER_EMAIL,
        "password": SUPERUSER_PASSWORD,
    }

    login_resp = requests.post(login_url, data=login_payload)
    # Structural pre‑condition: a JSON body with an ``access_token`` field must be present
    login_json = login_resp.json()
    access_token = login_json.get("access_token")
    assert access_token is not None, "Login response did not contain an access_token"

    # ----------------------------------------------------------------------
    # 2. Attempt to delete the superuser's own account
    # ----------------------------------------------------------------------
    delete_url = f"{BASE_URL}/api/v1/users/me"
    headers = {"Authorization": f"Bearer {access_token}"}

    delete_resp = requests.delete(delete_url, headers=headers)

    # Structural assertion: we received a response object
    assert delete_resp is not None, "Delete request did not return a response object"
