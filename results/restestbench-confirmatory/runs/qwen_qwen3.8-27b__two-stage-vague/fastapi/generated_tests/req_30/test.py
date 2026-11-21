import pytest
import requests

BASE_URL = "http://localhost:8000"
LOGIN_URL = f"{BASE_URL}/api/v1/login/access-token"
UPDATE_PASSWORD_URL = f"{BASE_URL}/api/v1/users/me/password"

ADMIN_EMAIL = "admin@example.com"
ORIGINAL_PASSWORD = "password123"
NEW_PASSWORD = "newpassword456"


def login(email: str, password: str):
    """Attempt to log in and return the response."""
    data = {
        "grant_type": "password",
        "username": email,
        "password": password,
    }
    return requests.post(LOGIN_URL, data=data)


def test_superuser_can_change_password_and_change_it_back():
    # 1. The superuser can successfully log in with their credentials and obtain an access token.
    resp = login(ADMIN_EMAIL, ORIGINAL_PASSWORD)
    assert resp.status_code == 200, f"Expected 200 on initial login, got {resp.status_code}: {resp.text}"
    token_data = resp.json()
    assert "access_token" in token_data, "Response should contain an access_token"
    access_token = token_data["access_token"]
    headers = {"Authorization": f"Bearer {access_token}"}

    # 2. The superuser can change their own password from the current password to a new password.
    payload = {
        "current_password": ORIGINAL_PASSWORD,
        "new_password": NEW_PASSWORD,
    }
    resp = requests.patch(UPDATE_PASSWORD_URL, json=payload, headers=headers)
    assert resp.status_code == 200, f"Expected 200 on password change, got {resp.status_code}: {resp.text}"

    # 3. After changing the password, the superuser can no longer log in with the old password.
    resp_old = login(ADMIN_EMAIL, ORIGINAL_PASSWORD)
    assert resp_old.status_code != 200, "Login with old password should fail after password change"

    # 4. After changing the password, the superuser can successfully log in with the new password.
    resp_new = login(ADMIN_EMAIL, NEW_PASSWORD)
    assert resp_new.status_code == 200, f"Expected 200 on login with new password, got {resp_new.status_code}: {resp_new.text}"
    new_token_data = resp_new.json()
    assert "access_token" in new_token_data, "Response should contain an access_token"
    new_access_token = new_token_data["access_token"]
    new_headers = {"Authorization": f"Bearer {new_access_token}"}

    # 5. The superuser can change their password back to the original password using the new password as the current password.
    payload_back = {
        "current_password": NEW_PASSWORD,
        "new_password": ORIGINAL_PASSWORD,
    }
    resp_back = requests.patch(UPDATE_PASSWORD_URL, json=payload_back, headers=new_headers)
    assert resp_back.status_code == 200, f"Expected 200 on password change back, got {resp_back.status_code}: {resp_back.text}"

    # 6. After changing the password back, the superuser can successfully log in with the original password.
    resp_final = login(ADMIN_EMAIL, ORIGINAL_PASSWORD)
    assert resp_final.status_code == 200, f"Expected 200 on final login with original password, got {resp_final.status_code}: {resp_final.text}"
