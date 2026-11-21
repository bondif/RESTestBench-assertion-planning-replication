import uuid
import requests
import pytest

BASE_URL = "http://localhost:8000"


def test_create_two_users_and_verify_in_list():
    # Step 1: Authenticate as superuser
    login_payload = {
        "grant_type": "password",
        "username": "admin@example.com",
        "password": "password123",
    }
    login_resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data=login_payload,
    )
    assert login_resp.status_code == 200, f"Login failed: {login_resp.status_code} {login_resp.text}"
    token_data = login_resp.json()
    access_token = token_data["access_token"]
    headers = {"Authorization": f"Bearer {access_token}"}

    # Step 2: Create two distinct users
    unique_suffix = str(uuid.uuid4())
    email1 = f"user1_{unique_suffix}@example.com"
    email2 = f"user2_{unique_suffix}@example.com"
    password = "password123"

    user1_payload = {
        "email": email1,
        "password": password,
    }
    user1_resp = requests.post(
        f"{BASE_URL}/api/v1/users/",
        json=user1_payload,
        headers=headers,
    )
    assert user1_resp.status_code == 200, f"Create user1 failed: {user1_resp.status_code} {user1_resp.text}"
    user1_data = user1_resp.json()
    user1_id = user1_data["id"]
    user1_email = user1_data["email"]

    user2_payload = {
        "email": email2,
        "password": password,
    }
    user2_resp = requests.post(
        f"{BASE_URL}/api/v1/users/",
        json=user2_payload,
        headers=headers,
    )
    assert user2_resp.status_code == 200, f"Create user2 failed: {user2_resp.status_code} {user2_resp.text}"
    user2_data = user2_resp.json()
    user2_id = user2_data["id"]
    user2_email = user2_data["email"]

    # Step 3: Retrieve the list of all users
    list_resp = requests.get(
        f"{BASE_URL}/api/v1/users/",
        headers=headers,
    )

    # Planned assertions:
    # 1. The response status for retrieving the list of all users is 200.
    assert list_resp.status_code == 200, f"Expected 200, got {list_resp.status_code}"

    # 2. The response JSON contains a top-level 'data' collection.
    # 3. The response JSON contains a top-level 'count' key.
    list_data = list_resp.json()
    assert "data" in list_data, "Response JSON does not contain top-level 'data' key"
    assert "count" in list_data, "Response JSON does not contain top-level 'count' key"

    # 4. Both created users appear in the 'data' collection by checking that their emails are present.
    # 5. For each created user, the email in the list matches the email used during creation.
    emails_in_list = [user["email"] for user in list_data["data"]]
    assert user1_email in emails_in_list, f"User1 email {user1_email} not found in list"
    assert user2_email in emails_in_list, f"User2 email {user2_email} not found in list"

    # Verify that the email in the list matches the email used during creation
    # (This is implicitly checked by the above assertions since we compare the exact email strings)
    # But to be explicit per the requirement:
    for user in list_data["data"]:
        if user["id"] == user1_id:
            assert user["email"] == user1_email, f"Email mismatch for user1: {user['email']} != {user1_email}"
        if user["id"] == user2_id:
            assert user["email"] == user2_email, f"Email mismatch for user2: {user['email']} != {user2_email}"
