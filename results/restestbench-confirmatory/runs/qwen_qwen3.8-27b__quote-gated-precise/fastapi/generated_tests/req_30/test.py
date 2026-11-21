import requests
import uuid

BASE_URL = "http://localhost:8000"
EMAIL = "admin@example.com"
ORIGINAL_PASSWORD = "password123"
NEW_PASSWORD = f"newpass_{uuid.uuid4().hex[:8]}"


def test_update_and_revert_superuser_password():
    # Step 1: Authenticate with original credentials to get access token
    login_resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={
            "grant_type": "password",
            "username": EMAIL,
            "password": ORIGINAL_PASSWORD,
        },
    )
    assert login_resp.status_code == 200, f"Initial login failed: {login_resp.status_code} {login_resp.text}"
    token = login_resp.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # Step 2: Update password to NEW_PASSWORD
    update_resp = requests.patch(
        f"{BASE_URL}/api/v1/users/me/password",
        headers=headers,
        json={
            "current_password": ORIGINAL_PASSWORD,
            "new_password": NEW_PASSWORD,
        },
    )
    # Assertion 1: response status code is 200
    assert update_resp.status_code == 200, f"Password update failed: {update_resp.status_code} {update_resp.text}"
    # Assertion 2: response body contains 'message' == 'Password updated successfully'
    body = update_resp.json()
    assert body.get("message") == "Password updated successfully", f"Unexpected message: {body}"

    # Step 3: Verify login with NEW password succeeds
    new_login_resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={
            "grant_type": "password",
            "username": EMAIL,
            "password": NEW_PASSWORD,
        },
    )
    # Assertion 3: login with new password succeeds
    assert new_login_resp.status_code == 200, f"Login with new password failed: {new_login_resp.status_code} {new_login_resp.text}"
    new_token = new_login_resp.json()["access_token"]
    new_headers = {"Authorization": f"Bearer {new_token}"}

    # Step 4: Revert password back to ORIGINAL_PASSWORD
    revert_resp = requests.patch(
        f"{BASE_URL}/api/v1/users/me/password",
        headers=new_headers,
        json={
            "current_password": NEW_PASSWORD,
            "new_password": ORIGINAL_PASSWORD,
        },
    )
    # Assertion 4: response status code for revert is 200
    assert revert_resp.status_code == 200, f"Password revert failed: {revert_resp.status_code} {revert_resp.text}"

    # Step 5: Verify login with ORIGINAL password succeeds again
    orig_login_resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={
            "grant_type": "password",
            "username": EMAIL,
            "password": ORIGINAL_PASSWORD,
        },
    )
    # Assertion 5: login with original password succeeds after reverting
    assert orig_login_resp.status_code == 200, f"Login with original password failed: {orig_login_resp.status_code} {orig_login_resp.text}"
