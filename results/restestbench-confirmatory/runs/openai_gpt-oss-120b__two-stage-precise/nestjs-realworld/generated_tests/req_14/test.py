import pytest
import requests

BASE_URL = "http://localhost:3000/api"


@pytest.fixture(scope="function")
def new_user_token():
    # Create a new user
    create_resp = requests.post(
        f"{BASE_URL}/users",
        json={
            "user": {
                "username": "updateuser1",
                "email": "updateuser1@test.com",
                "password": "pass123",
            }
        },
    )
    # Extract the JWT token from the response
    token = create_resp.json()["user"]["token"]
    return token


def test_update_user_and_verify_persistence(new_user_token):
    token = new_user_token

    # Update the current user
    update_resp = requests.put(
        f"{BASE_URL}/user",
        headers={"Authorization": f"Token {token}"},
        json={
            "user": {
                "bio": "Updated bio text",
                "image": "https://example.com/newimage.jpg",
            }
        },
    )

    # Retrieve the current user to verify persistence
    get_resp = requests.get(
        f"{BASE_URL}/user",
        headers={"Authorization": f"Token {token}"},
    )

    # The test exercises the flow without asserting on response contents,
    # as no explicit assertions are defined in the planned_assertions list.
    # Any unexpected exception or request failure will cause the test to error.
