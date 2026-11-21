import requests
import pytest

BASE_URL = "http://localhost:8000"


def test_admin_cannot_change_user_email_to_existing():
    # Login as admin
    login_data = {
        "username": "admin@example.com",
        "password": "password123"
    }
    login_resp = requests.post(f"{BASE_URL}/api/v1/login/access-token", data=login_data)
    assert login_resp.status_code == 200, f"Admin login failed: {login_resp.text}"
    token = login_resp.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # Get list of users to find two distinct users
    users_resp = requests.get(f"{BASE_URL}/api/v1/users/", headers=headers)
    assert users_resp.status_code == 200, f"Failed to fetch users: {users_resp.text}"
    users_data = users_resp.json()
    users = users_data["data"]
    
    assert len(users) >= 2, "Need at least two users to test email conflict"
    
    # Pick two users: one to update, one whose email we'll try to assign
    target_user = users[0]
    other_user = users[1]
    
    # Ensure they are different users
    assert target_user["id"] != other_user["id"], "Selected users must be distinct"
    
    # Attempt to change target_user's email to other_user's email
    update_payload = {
        "email": other_user["email"]
    }
    
    update_resp = requests.patch(
        f"{BASE_URL}/api/v1/users/{target_user['id']}",
        headers=headers,
        json=update_payload
    )
    
    # The requirement states an admin cannot change a user's email to an email already used by another user.
    # This implies the operation should fail. Common status codes for this are 400, 409, or 422.
    # We assert that the request was NOT successful (i.e., not 200).
    assert update_resp.status_code != 200, "Admin was able to change user's email to an existing email, which should be prevented."
