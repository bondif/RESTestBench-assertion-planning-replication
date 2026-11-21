import pytest
import requests

BASE_URL = "http://localhost:8000"


def get_access_token(email: str, password: str) -> str:
    """Obtain OAuth2 access token for given credentials."""
    token_url = f"{BASE_URL}/api/v1/login/access-token"
    payload = {
        "grant_type": "password",
        "username": email,
        "password": password,
        "scope": "",
    }
    resp = requests.post(token_url, data=payload)
    assert resp.status_code == 200, f"Token request failed: {resp.text}"
    data = resp.json()
    assert "access_token" in data, "access_token missing in token response"
    return data["access_token"]


def test_superuser_cannot_delete_own_account():
    # ---- Arrange -----------------------------------------------------------
    # Credentials for the default superuser (commonly present in the template)
    superuser_email = "admin@admin.com"
    superuser_password = "admin"

    # Obtain JWT token
    token = get_access_token(superuser_email, superuser_password)
    headers = {"Authorization": f"Bearer {token}"}

    # ---- Act ---------------------------------------------------------------
    delete_url = f"{BASE_URL}/api/v1/users/me"
    delete_resp = requests.delete(delete_url, headers=headers)

    # ---- Assert ------------------------------------------------------------
    # The API must refuse deletion of a superuser's own account.
    # Expected status code is 400 (Bad Request) according to typical implementation.
    assert delete_resp.status_code == 400, (
        f"Expected status 400, got {delete_resp.status_code}. "
        f"Response body: {delete_resp.text}"
    )

    # Response should be a JSON object containing an error description.
    try:
        json_body = delete_resp.json()
    except ValueError:
        pytest.fail("Response is not valid JSON")

    # The error payload usually follows the HTTPValidationError schema:
    # {"detail": [{"loc": [...], "msg": "...", "type": "..."}]}
    assert isinstance(json_body, dict), "Error response is not a JSON object"
    assert "detail" in json_body, "Error response missing 'detail' field"
    assert isinstance(json_body["detail"], list), "'detail' field is not a list"
    assert len(json_body["detail"]) > 0, "'detail' list is empty"

    # Verify that at least one error message mentions superuser protection
    messages = [item.get("msg", "").lower() for item in json_body["detail"] if isinstance(item, dict)]
    assert any("superuser" in msg for msg in messages), (
        "Error messages do not indicate superuser protection: " + str(messages)
    )
