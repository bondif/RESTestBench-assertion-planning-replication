import uuid

import pytest
import requests


@pytest.mark.parametrize(
    "admin_email,admin_password",
    [("admin@example.com", "password123")],
)
def test_delete_nonexistent_user(admin_email: str, admin_password: str) -> None:
    base_url = "http://localhost:8000"

    # ------------------------------------------------------------------
    # 1. Obtain an access token for the admin user
    # ------------------------------------------------------------------
    token_resp = requests.post(
        f"{base_url}/api/v1/login/access-token",
        data={
            "grant_type": "password",
            "username": admin_email,
            "password": admin_password,
        },
    )
    assert token_resp.status_code == 200, f"Login failed: {token_resp.text}"
    token_json = token_resp.json()
    assert "access_token" in token_json, "Token response missing 'access_token'"
    access_token = token_json["access_token"]
    auth_headers = {"Authorization": f"Bearer {access_token}"}

    # ------------------------------------------------------------------
    # 2. Attempt to delete a user that does not exist
    # ------------------------------------------------------------------
    non_existent_user_id = str(uuid.uuid4())
    delete_resp = requests.delete(
        f"{base_url}/api/v1/users/{non_existent_user_id}", headers=auth_headers
    )

    # The API should reject the operation. Expected status is 404 (Not Found).
    assert (
        delete_resp.status_code == 404
    ), f"Expected 404 for non‑existent user, got {delete_resp.status_code}: {delete_resp.text}"

    # ------------------------------------------------------------------
    # 3. Validate error payload structure
    # ------------------------------------------------------------------
    error_json = delete_resp.json()
    # FastAPI typically returns {"detail": "User not found"} for 404.
    assert "detail" in error_json, "Error response missing 'detail' field"
    assert isinstance(error_json["detail"], str), "'detail' should be a string message"
