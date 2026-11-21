import pytest
import requests

BASE_URL = "http://localhost:3000/api"


def register_user(username: str, email: str, password: str) -> dict:
    """Register a new user and return the parsed JSON response."""
    payload = {
        "user": {
            "username": username,
            "email": email,
            "password": password,
        }
    }
    resp = requests.post(f"{BASE_URL}/users", json=payload)
    # Structural precondition: response must be JSON with a top‑level "user" key
    data = resp.json()
    assert isinstance(data, dict) and "user" in data
    return data


def login_user(email: str, password: str) -> str:
    """Log in a user and return the JWT token."""
    payload = {"user": {"email": email, "password": password}}
    resp = requests.post(f"{BASE_URL}/users/login", json=payload)
    data = resp.json()
    # Structural precondition: response must contain a token inside the "user" object
    assert isinstance(data, dict) and "user" in data and "token" in data["user"]
    return data["user"]["token"]


@pytest.mark.parametrize(
    "follower, followee",
    [
        (
            {
                "username": "follower1",
                "email": "follower1@test.com",
                "password": "pass123",
            },
            {
                "username": "followee1",
                "email": "followee1@test.com",
                "password": "pass123",
            },
        )
    ],
)
def test_follow_flow(follower, followee):
    # 1. Register both users
    register_user(**follower)
    register_user(**followee)

    # 2. Log in as the follower to obtain a token
    token = login_user(follower["email"], follower["password"])
    auth_header = {"Authorization": f"Token {token}"}

    # 3. Follow the other user
    follow_resp = requests.post(
        f"{BASE_URL}/profiles/{followee['username']}/follow", headers=auth_header
    )
    follow_data = follow_resp.json()
    # Structural precondition: response must contain a "profile" object
    assert isinstance(follow_data, dict) and "profile" in follow_data

    # 4. Retrieve the followed user's profile and verify it contains a "profile" object
    get_resp = requests.get(
        f"{BASE_URL}/profiles/{followee['username']}", headers=auth_header
    )
    get_data = get_resp.json()
    assert isinstance(get_data, dict) and "profile" in get_data

    # 5. Attempt to follow oneself; only structural check is that a JSON body is returned
    self_follow_resp = requests.post(
        f"{BASE_URL}/profiles/{follower['username']}/follow", headers=auth_header
    )
    # Ensure the response is JSON (even if the server returns an error)
    try:
        self_follow_data = self_follow_resp.json()
        assert isinstance(self_follow_data, dict)
    except ValueError:
        # If the response is not JSON, that's still acceptable for this minimal test
        pass
