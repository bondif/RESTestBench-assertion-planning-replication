import pytest
import requests

BASE_URL = "http://localhost:8000"


def test_superuser_cannot_delete_self():
    # 1. Authenticate as superuser and obtain access token
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_payload = {
        "username": "admin@example.com",
        "password": "password123",
    }
    login_response = requests.post(login_url, data=login_payload)
    # Assertion: login returns HTTP 200
    assert login_response.status_code == 200
    login_json = login_response.json()
    # Assertion: response JSON contains an 'access_token' field
    assert "access_token" in login_json
    access_token = login_json["access_token"]

    # 2. Attempt to delete the authenticated user's own account
    delete_url = f"{BASE_URL}/api/v1/users/me"
    headers = {"Authorization": f"Bearer {access_token}"}
    delete_response = requests.delete(delete_url, headers=headers)

    # Assertion: delete returns HTTP 403
    assert delete_response.status_code == 403

    # Assertion: JSON response includes a 'detail' field with the expected message
    delete_json = delete_response.json()
    assert delete_json.get("detail") == "Super users are not allowed to delete themselves"
