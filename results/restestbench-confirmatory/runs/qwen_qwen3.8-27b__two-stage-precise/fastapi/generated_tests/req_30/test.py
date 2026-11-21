import requests
import uuid
import pytest

BASE_URL = "http://localhost:8000"


def test_superuser_password_update_and_revert():
    # Step 1: Authenticate using the existing superuser credentials
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_data = {
        "grant_type": "password",
        "username": "admin@example.com",
        "password": "password123"
    }
    resp = requests.post(login_url, data=login_data)
    assert resp.status_code == 200, f"Expected 200, got {resp.status_code}: {resp.text}"
    token_data = resp.json()
    assert "access_token" in token_data, "Response does not contain 'access_token'"
    access_token = token_data["access_token"]
    assert access_token, "Access token is empty"

    # Step 2: Update the superuser's own password
    update_password_url = f"{BASE_URL}/api/v1/users/me/password"
    new_password = f"newpass_{uuid.uuid4().hex[:8]}"
    update_payload = {
        "current_password": "password123",
        "new_password": new_password
    }
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }
    resp = requests.patch(update_password_url, json=update_payload, headers=headers)
    assert resp.status_code == 200, f"Expected 200, got {resp.status_code}: {resp.text}"
    body = resp.json()
    assert "message" in body, "Response body does not contain 'message'"
    assert body["message"] == "Password updated successfully", f"Expected 'Password updated successfully', got '{body['message']}'"

    # Step 3: Verify that login with the NEW password succeeds
    login_data_new = {
        "grant_type": "password",
        "username": "admin@example.com",
        "password": new_password
    }
    resp = requests.post(login_url, data=login_data_new)
    assert resp.status_code == 200, f"Expected 200, got {resp.status_code}: {resp.text}"
    token_data_new = resp.json()
    assert "access_token" in token_data_new, "Response does not contain 'access_token'"
    new_access_token = token_data_new["access_token"]
    assert new_access_token, "Access token is empty"

    # Step 4: Revert the password back to the original
    revert_payload = {
        "current_password": new_password,
        "new_password": "password123"
    }
    headers_new = {
        "Authorization": f"Bearer {new_access_token}",
        "Content-Type": "application/json"
    }
    resp = requests.patch(update_password_url, json=revert_payload, headers=headers_new)
    assert resp.status_code == 200, f"Expected 200, got {resp.status_code}: {resp.text}"

    # Step 5: Verify that login with the ORIGINAL password succeeds again
    login_data_orig = {
        "grant_type": "password",
        "username": "admin@example.com",
        "password": "password123"
    }
    resp = requests.post(login_url, data=login_data_orig)
    assert resp.status_code == 200, f"Expected 200, got {resp.status_code}: {resp.text}"
    token_data_orig = resp.json()
    assert "access_token" in token_data_orig, "Response does not contain 'access_token'"
    orig_access_token = token_data_orig["access_token"]
    assert orig_access_token, "Access token is empty"
