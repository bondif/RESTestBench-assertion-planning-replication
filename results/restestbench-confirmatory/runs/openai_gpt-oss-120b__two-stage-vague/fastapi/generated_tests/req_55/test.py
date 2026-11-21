import uuid
import requests
import pytest

BASE_URL = "http://localhost:8000"


def _signup_user() -> tuple[str, str]:
    """
    Register a new user via the public signup endpoint.
    Returns the (email, password) used for the account.
    """
    email = f"test_{uuid.uuid4().hex}@example.com"
    password = "StrongPass123!"  # meets the password schema requirements
    payload = {"email": email, "password": password}
    resp = requests.post(f"{BASE_URL}/api/v1/users/signup", json=payload)
    # The signup endpoint should succeed before we can test item creation.
    assert resp.status_code == 200, f"Signup failed: {resp.text}"
    return email, password


def _obtain_token(email: str, password: str) -> str:
    """
    Log in with the newly created user to obtain a JWT access token.
    """
    data = {"username": email, "password": password}
    resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data=data,  # form‑encoded as required by the spec
    )
    assert resp.status_code == 200, f"Login failed: {resp.text}"
    token = resp.json().get("access_token")
    assert token, "No access token returned"
    return token


def test_create_item_description_exceeds_max_length():
    """
    Item creation must reject a description that is exactly 256 characters long.
    The API should respond with HTTP 422 (validation error) and the item must not be created.
    """
    # Arrange: create a user and obtain an auth token
    email, password = _signup_user()
    token = _obtain_token(email, password)
    headers = {"Authorization": f"Bearer {token}"}

    # Act: attempt to create an item with a 256‑character description
    description_256 = "a" * 256  # exceeds the maxLength of 255 defined in the schema
    payload = {"title": "Test Item", "description": description_256}
    resp = requests.post(
        f"{BASE_URL}/api/v1/items/",
        json=payload,
        headers=headers,
    )

    # Assert: the request is rejected with a 422 status code
    assert resp.status_code == 422, f"Expected 422, got {resp.status_code}: {resp.text}"

    # Optional structural check: the response should contain a validation error detail
    json_body = resp.json()
    assert "detail" in json_body, "Validation error response missing 'detail' field"
    # Ensure at least one validation error mentions the 'description' field
    assert any(
        "description" in ".".join(str(loc) for loc in err.get("loc", []))
        for err in json_body["detail"]
    ), "No validation error for 'description' field found"
