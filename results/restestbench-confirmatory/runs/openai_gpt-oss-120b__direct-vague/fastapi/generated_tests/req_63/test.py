import uuid

import pytest
import requests


BASE_URL = "http://localhost:8000"


def register_user(email: str, password: str, full_name: str) -> dict:
    """Register a new user via the public signup endpoint."""
    resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json={"email": email, "password": password, "full_name": full_name},
    )
    assert resp.status_code == 200, f"Signup failed: {resp.text}"
    data = resp.json()
    # basic sanity checks
    assert isinstance(data, dict)
    assert "email" in data and data["email"] == email
    assert "id" in data
    return data


def obtain_token(username: str, password: str) -> str:
    """Obtain an OAuth2 access token using the password grant."""
    resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={"username": username, "password": password},
    )
    assert resp.status_code == 200, f"Token request failed: {resp.text}"
    token_data = resp.json()
    assert isinstance(token_data, dict)
    assert "access_token" in token_data
    return token_data["access_token"]


def create_item(token: str, payload: dict) -> requests.Response:
    """Attempt to create an item with the supplied JSON payload."""
    headers = {"Authorization": f"Bearer {token}"}
    return requests.post(f"{BASE_URL}/api/v1/items/", json=payload, headers=headers)


def test_item_creation_rejects_null_title():
    # ----- Arrange -----------------------------------------------------------
    # generate a unique user to avoid collisions
    unique_id = uuid.uuid4().hex
    email = f"test_user_{unique_id}@example.com"
    password = "StrongPass123!"
    full_name = "Test User"

    # register and log in
    register_user(email=email, password=password, full_name=full_name)
    token = obtain_token(username=email, password=password)

    # payload with explicit null title
    payload = {"title": None, "description": "A description"}

    # ----- Act ---------------------------------------------------------------
    response = create_item(token=token, payload=payload)

    # ----- Assert ------------------------------------------------------------
    # The API must reject the request with a 422 Unprocessable Entity
    assert response.status_code == 422, f"Expected 422, got {response.status_code}: {response.text}"

    json_body = response.json()
    # The response must follow the HTTPValidationError schema
    assert isinstance(json_body, dict), "Response body is not a JSON object"
    assert "detail" in json_body, "Missing 'detail' in validation error response"
    assert isinstance(json_body["detail"], list), "'detail' should be a list"

    # At least one validation error should refer to the 'title' field
    title_errors = [
        err for err in json_body["detail"]
        if isinstance(err, dict) and "loc" in err and any(part == "title" for part in err["loc"])
    ]
    assert title_errors, "No validation error reported for the 'title' field"

    # The error message should indicate that null is not allowed / field is required
    # (exact wording may vary, so we only check that a message is present)
    for err in title_errors:
        assert "msg" in err and isinstance(err["msg"], str), "Validation error missing message"
