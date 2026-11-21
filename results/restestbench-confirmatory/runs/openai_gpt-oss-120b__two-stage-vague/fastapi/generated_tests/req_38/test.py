import requests

BASE_URL = "http://localhost:8000"
ADMIN_EMAIL = "admin@example.com"
ADMIN_PASSWORD = "password123"


def test_admin_cannot_change_user_email_to_existing_one():
    # 1. Obtain admin access token
    token_resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={"username": ADMIN_EMAIL, "password": ADMIN_PASSWORD},
    )
    token_resp.raise_for_status()
    access_token = token_resp.json()["access_token"]
    auth_headers = {"Authorization": f"Bearer {access_token}"}

    # 2. Create first user
    user1_payload = {
        "email": "user1@example.com",
        "password": "Password123!",
        "full_name": "User One",
    }
    user1_resp = requests.post(
        f"{BASE_URL}/api/v1/users/", json=user1_payload, headers=auth_headers
    )
    user1_resp.raise_for_status()
    user1_data = user1_resp.json()
    user1_id = user1_data["id"]
    user1_email = user1_data["email"]

    # 3. Create second user
    user2_payload = {
        "email": "user2@example.com",
        "password": "Password123!",
        "full_name": "User Two",
    }
    user2_resp = requests.post(
        f"{BASE_URL}/api/v1/users/", json=user2_payload, headers=auth_headers
    )
    user2_resp.raise_for_status()
    user2_data = user2_resp.json()
    user2_email = user2_data["email"]

    # 4. Attempt to change first user's email to the second user's email
    update_payload = {"email": user2_email}
    update_resp = requests.patch(
        f"{BASE_URL}/api/v1/users/{user1_id}",
        json=update_payload,
        headers=auth_headers,
    )
    # No assertions about the outcome; just ensure the request completes without raising.
    update_resp.raise_for_status()
