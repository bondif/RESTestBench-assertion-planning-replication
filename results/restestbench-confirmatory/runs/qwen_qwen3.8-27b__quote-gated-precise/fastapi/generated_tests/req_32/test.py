import uuid
import requests
import pytest

BASE_URL = "http://localhost:8000"


def test_update_email_conflict():
    # Generate unique emails
    suffix = str(uuid.uuid4())
    email1 = f"user1_{suffix}@example.com"
    email2 = f"user2_{suffix}@example.com"
    password = "password123"

    # Register first user
    resp1 = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json={"email": email1, "password": password, "full_name": "User One"}
    )
    assert resp1.status_code == 200, f"Failed to register first user: {resp1.text}"

    # Register second user
    resp2 = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json={"email": email2, "password": password, "full_name": "User Two"}
    )
    assert resp2.status_code == 200, f"Failed to register second user: {resp2.text}"

    # Login as first user to get access token
    login_resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={"username": email1, "password": password}
    )
    assert login_resp.status_code == 200, f"Failed to login: {login_resp.text}"
    token = login_resp.json()["access_token"]

    # Attempt to update first user's email to the second user's email
    headers = {"Authorization": f"Bearer {token}"}
    update_resp = requests.patch(
        f"{BASE_URL}/api/v1/users/me",
        json={"email": email2},
        headers=headers
    )

    # Planned assertions
    assert update_resp.status_code == 409, f"Expected 409, got {update_resp.status_code}"
    body = update_resp.json()
    assert "detail" in body, "Response body missing 'detail' field"
    assert body["detail"] == "User with this email already exists", f"Unexpected detail: {body['detail']}"
