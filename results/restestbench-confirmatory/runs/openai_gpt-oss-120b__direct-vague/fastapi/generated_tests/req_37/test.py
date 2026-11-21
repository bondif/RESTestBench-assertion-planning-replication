import uuid

import pytest
import requests


BASE_URL = "http://localhost:8000"
LOGIN_URL = f"{BASE_URL}/api/v1/login/access-token"
UPDATE_USER_URL_TEMPLATE = f"{BASE_URL}/api/v1/users/{{user_id}}"


@pytest.mark.parametrize(
    "email,password",
    [("admin@example.com", "password123")],
)
def test_admin_update_nonexistent_user_fails(email: str, password: str):
    # 1. Obtain an access token for the admin user
    login_response = requests.post(
        LOGIN_URL,
        data={
            "username": email,
            "password": password,
            # grant_type defaults to "password" in the spec; include for clarity
            "grant_type": "password",
        },
        timeout=10,
    )
    assert login_response.status_code == 200, f"Login failed: {login_response.text}"
    login_json = login_response.json()
    assert isinstance(login_json, dict), "Login response is not a JSON object"
    assert "access_token" in login_json, "Missing access_token in login response"
    token = login_json["access_token"]
    assert isinstance(token, str) and token, "access_token is not a non‑empty string"

    # 2. Prepare a random UUID that does not correspond to any existing user
    random_user_id = str(uuid.uuid4())

    # 3. Attempt to update the non‑existent user as admin
    update_url = UPDATE_USER_URL_TEMPLATE.format(user_id=random_user_id)
    headers = {"Authorization": f"Bearer {token}"}
    update_response = requests.patch(
        update_url,
        json={},  # empty payload is valid according to the schema
        headers=headers,
        timeout=10,
    )

    # 4. Verify that the update fails with the expected status code and structure
    # FastAPI typically returns 404 for a missing resource; the spec lists 422 for validation errors.
    # We accept either 404 or 422 but enforce that it is not a success (200).
    assert update_response.status_code in (404, 422), (
        f"Expected status 404 or 422, got {update_response.status_code}: {update_response.text}"
    )

    # The error response should be a JSON object containing a "detail" field
    error_json = update_response.json()
    assert isinstance(error_json, dict), "Error response is not a JSON object"
    assert "detail" in error_json, "Error response missing 'detail' field"
    # The "detail" field is typically a list of validation errors or a string message
    detail = error_json["detail"]
    assert isinstance(detail, (list, str, dict)), "'detail' field has unexpected type"

    # If a list is returned, ensure each entry follows the ValidationError schema
    if isinstance(detail, list):
        for entry in detail:
            assert isinstance(entry, dict), "Each detail entry must be an object"
            for key in ("loc", "msg", "type"):
                assert key in entry, f"Detail entry missing '{key}' key"
                assert isinstance(entry[key], (list, str)), f"Detail entry '{key}' has unexpected type"
