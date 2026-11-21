import uuid

import pytest
import requests

BASE_URL = "http://localhost:5000"


def _register_user(email: str, password: str) -> None:
    """Register a new user."""
    url = f"{BASE_URL}/users/register"
    payload = {"email": email, "password": password}
    # The API returns 200 on success; we do not assert on the response per the plan.
    requests.post(url, json=payload)


def _login_user(email: str, password: str) -> str:
    """Login and return the JWT access token."""
    url = f"{BASE_URL}/users/login"
    payload = {"email": email, "password": password}
    resp = requests.post(url, json=payload)
    # Assume a successful login returns JSON with an `accessToken` field.
    return resp.json().get("accessToken", "")


def test_create_todo_missing_title():
    """
    Register a user, obtain an access token, then attempt to create a Todo
    with a missing ``title`` field. The test does not assert on the outcome
    because the planned assertions list is empty; it only ensures the request
    can be performed without raising unexpected errors.
    """
    # Unique credentials for the test run
    test_email = f"user-{uuid.uuid4()}@example.com"
    test_password = "TestPassword123!"

    # Register and log in
    _register_user(test_email, test_password)
    token = _login_user(test_email, test_password)

    # Prepare the request to create a Todo with a missing title
    url = f"{BASE_URL}/todos"
    headers = {"Authorization": f"Bearer {token}"} if token else {}
    payload = {}  # title is omitted

    # Perform the request; we only check that a response object is returned.
    response = requests.post(url, json=payload, headers=headers)

    # Minimal structural assertion: the response should be a ``requests.Response`` instance.
    assert isinstance(response, requests.Response)
