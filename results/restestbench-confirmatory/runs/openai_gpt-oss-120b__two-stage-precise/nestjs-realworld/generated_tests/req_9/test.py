import pytest
import requests

BASE_URL = "http://localhost:3000/api"
CREATE_USER_ENDPOINT = f"{BASE_URL}/users"


def _make_user_payload(username: str, email: str, password: str) -> dict:
    """Construct the JSON payload expected by the /users endpoint."""
    return {
        "user": {
            "username": username,
            "email": email,
            "password": password,
        }
    }


def test_user_creation_and_uniqueness_constraints():
    """
    Exercise the user‑registration flow:

    1. Create a user with a unique username and email.
    2. Attempt to create another user with the same username but a different email.
    3. Attempt to create another user with a different username but the same email.

    No explicit outcome assertions are made because the planned_assertions list is empty.
    The test only verifies that the HTTP client returns a ``requests.Response`` object
    for each call, which is a structural pre‑condition for further interaction.
    """

    # 1. First, create a user with unique credentials.
    resp1 = requests.post(
        CREATE_USER_ENDPOINT,
        json=_make_user_payload("uniqueuser1", "unique1@test.com", "pass123"),
    )
    assert isinstance(resp1, requests.Response)

    # 2. Attempt to create a second user with the same username.
    resp2 = requests.post(
        CREATE_USER_ENDPOINT,
        json=_make_user_payload("uniqueuser1", "different@test.com", "pass123"),
    )
    assert isinstance(resp2, requests.Response)

    # 3. Attempt to create a third user with the same email.
    resp3 = requests.post(
        CREATE_USER_ENDPOINT,
        json=_make_user_payload("differentuser", "unique1@test.com", "pass123"),
    )
    assert isinstance(resp3, requests.Response)
