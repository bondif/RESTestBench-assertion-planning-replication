import uuid

import pytest
import requests

BASE_URL = "http://localhost:8000"


def signup_user(email: str, password: str, full_name: str = "Test User"):
    """Create a user via the public signup endpoint."""
    resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json={"email": email, "password": password, "full_name": full_name},
    )
    resp.raise_for_status()
    return resp.json()  # returns UserPublic schema


def login_user(username: str, password: str):
    """Obtain an access token for a user."""
    resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={"username": username, "password": password},
    )
    resp.raise_for_status()
    token_data = resp.json()
    # structural precondition: token response must contain an access token
    assert "access_token" in token_data
    return token_data["access_token"]


def create_item(token: str, title: str, description: str = None):
    """Create an item owned by the authenticated user."""
    headers = {"Authorization": f"Bearer {token}"}
    payload = {"title": title}
    if description is not None:
        payload["description"] = description
    resp = requests.post(f"{BASE_URL}/api/v1/items/", json=payload, headers=headers)
    resp.raise_for_status()
    return resp.json()  # returns ItemPublic schema


def read_item(token: str, item_id: str):
    """Attempt to read an item by its ID."""
    headers = {"Authorization": f"Bearer {token}"}
    return requests.get(f"{BASE_URL}/api/v1/items/{item_id}", headers=headers)


@pytest.mark.parametrize(
    "title,description",
    [
        ("First Item", "Owned by first user"),
    ],
)
def test_second_user_cannot_read_other_user_item(title, description):
    # ----- Arrange: create two distinct users -----
    pwd = "StrongPass123!"
    user1_email = f"user1-{uuid.uuid4()}@example.com"
    user2_email = f"user2-{uuid.uuid4()}@example.com"

    user1 = signup_user(user1_email, pwd)
    user2 = signup_user(user2_email, pwd)

    # capture user IDs for later assertions
    user1_id = user1["id"]
    user2_id = user2["id"]

    token1 = login_user(user1_email, pwd)
    token2 = login_user(user2_email, pwd)

    # ----- Act: user1 creates an item -----
    created_item = create_item(token1, title=title, description=description)

    # ----- Assert: owner_id matches creating user's id (planned assertion 1) -----
    assert created_item["owner_id"] == user1_id

    item_id = created_item["id"]

    # ----- Act: user2 attempts to read the same item -----
    read_resp = read_item(token2, item_id)

    # ----- Assert: request is denied with a non‑200 status (planned assertion 2) -----
    assert read_resp.status_code != 200

    # ----- Assert: response body does not contain the item data (planned assertion 3) -----
    try:
        body = read_resp.json()
    except ValueError:
        # If response is not JSON, it certainly does not contain the item fields.
        body = {}

    # The item fields we expect are 'title', 'description', and 'owner_id'.
    for field in ("title", "description", "owner_id"):
        assert field not in body
