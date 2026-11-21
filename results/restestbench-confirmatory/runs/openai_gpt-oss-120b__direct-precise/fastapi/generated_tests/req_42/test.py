import uuid

import pytest
import requests


BASE_URL = "http://localhost:8000"


def test_delete_nonexistent_user_returns_404():
    # Step 1: Authenticate as superuser and obtain access token
    auth_url = f"{BASE_URL}/api/v1/login/access-token"
    auth_payload = {
        "username": "admin@example.com",
        "password": "password123",
    }
    auth_response = requests.post(auth_url, data=auth_payload)
    assert auth_response.status_code == 200, f"Auth failed: {auth_response.text}"
    auth_json = auth_response.json()
    assert isinstance(auth_json, dict), "Auth response is not JSON object"
    assert "access_token" in auth_json, "Auth response missing access_token"
    access_token = auth_json["access_token"]
    assert isinstance(access_token, str) and access_token, "Invalid access_token value"

    # Step 2: Attempt to delete a non‑existent user
    non_existent_user_id = str(uuid.uuid4())
    delete_url = f"{BASE_URL}/api/v1/users/{non_existent_user_id}"
    headers = {"Authorization": f"Bearer {access_token}"}
    delete_response = requests.delete(delete_url, headers=headers)

    # Step 3: Verify the response
    assert delete_response.status_code == 404, (
        f"Expected 404 Not Found, got {delete_response.status_code}: {delete_response.text}"
    )
    # Ensure response is JSON
    try:
        delete_json = delete_response.json()
    except ValueError as exc:
        pytest.fail(f"Response is not valid JSON: {exc}")

    assert isinstance(delete_json, dict), "Delete response JSON is not an object"
    assert "detail" in delete_json, "Delete response JSON missing 'detail' field"
    assert delete_json["detail"] == "User not found", (
        f"Unexpected detail message: {delete_json['detail']}"
    )
