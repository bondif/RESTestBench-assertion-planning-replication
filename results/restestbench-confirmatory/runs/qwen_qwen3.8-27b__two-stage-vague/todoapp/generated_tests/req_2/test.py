import pytest
import requests

BASE_URL = "http://localhost:5000"


def _register_and_login(email: str, password: str) -> str:
    """Register a user and log in, returning the access token."""
    # Register
    reg_resp = requests.post(
        f"{BASE_URL}/users/register",
        json={"email": email, "password": password},
    )
    # Login
    login_resp = requests.post(
        f"{BASE_URL}/users/login",
        json={"email": email, "password": password},
    )
    assert login_resp.status_code == 200, f"Login failed: {login_resp.text}"
    data = login_resp.json()
    return data["accessToken"]


def test_create_todo_without_title_returns_validation_error():
    """
    Test that creating a todo without a title (missing, null, or empty)
    returns a 400 status code with appropriate validation error details.
    """
    email = "test_validation_user@example.com"
    password = "TestPassword123!"
    
    # Setup: register and login to get a valid token
    token = _register_and_login(email, password)
    headers = {"Authorization": f"Bearer {token}"}

    # Test case 1: Missing 'title' field
    resp1 = requests.post(
        f"{BASE_URL}/todos",
        json={"isComplete": False},
        headers=headers,
    )
    assert resp1.status_code == 400, f"Expected 400 for missing title, got {resp1.status_code}"
    body1 = resp1.json()
    assert body1.get("title") == "One or more validation errors occurred.", \
        f"Expected validation title, got: {body1.get('title')}"
    assert "errors" in body1, "Response body missing 'errors' object"
    assert "title" in body1["errors"], f"Expected 'title' key in errors, got: {list(body1['errors'].keys())}"

    # Test case 2: 'title' is null
    resp2 = requests.post(
        f"{BASE_URL}/todos",
        json={"title": None, "isComplete": False},
        headers=headers,
    )
    assert resp2.status_code == 400, f"Expected 400 for null title, got {resp2.status_code}"
    body2 = resp2.json()
    assert body2.get("title") == "One or more validation errors occurred.", \
        f"Expected validation title, got: {body2.get('title')}"
    assert "errors" in body2, "Response body missing 'errors' object"
    assert "title" in body2["errors"], f"Expected 'title' key in errors, got: {list(body2['errors'].keys())}"

    # Test case 3: 'title' is empty string
    resp3 = requests.post(
        f"{BASE_URL}/todos",
        json={"title": "", "isComplete": False},
        headers=headers,
    )
    assert resp3.status_code == 400, f"Expected 400 for empty title, got {resp3.status_code}"
    body3 = resp3.json()
    assert body3.get("title") == "One or more validation errors occurred.", \
        f"Expected validation title, got: {body3.get('title')}"
    assert "errors" in body3, "Response body missing 'errors' object"
    assert "title" in body3["errors"], f"Expected 'title' key in errors, got: {list(body3['errors'].keys())}"
