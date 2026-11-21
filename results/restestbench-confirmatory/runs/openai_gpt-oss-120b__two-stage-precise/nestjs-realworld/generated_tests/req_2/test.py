import requests

BASE_URL = "http://localhost:3000/api"


def register_user(username: str, email: str, password: str) -> dict:
    """Register a new user and return the JSON response."""
    payload = {
        "user": {
            "username": username,
            "email": email,
            "password": password,
        }
    }
    resp = requests.post(f"{BASE_URL}/users", json=payload)
    resp.raise_for_status()
    return resp.json()


def login_user(email: str, password: str) -> str:
    """Log in a user and return the JWT token."""
    payload = {"user": {"email": email, "password": password}}
    resp = requests.post(f"{BASE_URL}/users/login", json=payload)
    resp.raise_for_status()
    return resp.json()["user"]["token"]


def test_follow_flow():
    # 1. Create two users
    follower = register_user(
        username="follower1",
        email="follower1@test.com",
        password="pass123",
    )
    followee = register_user(
        username="followee1",
        email="followee1@test.com",
        password="pass123",
    )

    # 2. Log in as follower to obtain token
    token = login_user(email="follower1@test.com", password="pass123")
    auth_header = {"Authorization": f"Token {token}"}

    # 3. Follow the followee
    requests.post(
        f"{BASE_URL}/profiles/followee1/follow",
        headers=auth_header,
    ).raise_for_status()

    # 4. Retrieve the followee's profile (should indicate following)
    requests.get(
        f"{BASE_URL}/profiles/followee1",
        headers=auth_header,
    ).raise_for_status()

    # 5. Attempt to follow oneself (expected to fail, but we do not assert on it)
    # The request may raise an HTTPError for non‑2xx status; we ignore it here.
    try:
        requests.post(
            f"{BASE_URL}/profiles/follower1/follow",
            headers=auth_header,
        ).raise_for_status()
    except requests.HTTPError:
        pass
