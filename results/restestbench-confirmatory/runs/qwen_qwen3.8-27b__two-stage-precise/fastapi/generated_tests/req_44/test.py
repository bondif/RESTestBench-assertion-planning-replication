import pytest
import requests
import uuid

BASE_URL = "http://localhost:8000"


def test_normal_user_cannot_delete_another_user():
    # Generate unique emails for the two users
    unique_id = str(uuid.uuid4())
    email1 = f"user1_{unique_id}@example.com"
    email2 = f"user2_{unique_id}@example.com"
    password = "password123"

    # Step 1: Register the first normal user
    signup1_resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json={
            "email": email1,
            "password": password,
            "full_name": "User One"
        }
    )
    assert signup1_resp.status_code == 200, f"Expected 200 for first user signup, got {signup1_resp.status_code}: {signup1_resp.text}"

    # Step 2: Authenticate the first user to obtain an access token
    login1_resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={
            "username": email1,
            "password": password
        }
    )
    assert login1_resp.status_code == 200, f"Expected 200 for first user login, got {login1_resp.status_code}: {login1_resp.text}"
    token1 = login1_resp.json()["access_token"]
    assert token1, "Access token should not be empty"

    # Step 3: Register the second normal user
    signup2_resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json={
            "email": email2,
            "password": password,
            "full_name": "User Two"
        }
    )
    assert signup2_resp.status_code == 200, f"Expected 200 for second user signup, got {signup2_resp.status_code}: {signup2_resp.text}"
    user2_id = signup2_resp.json()["id"]

    # Step 4: Attempt to delete the second user using the first user's token
    delete_resp = requests.delete(
        f"{BASE_URL}/api/v1/users/{user2_id}",
        headers={
            "Authorization": f"Bearer {token1}"
        }
    )
    assert delete_resp.status_code == 403, f"Expected 403 for delete attempt, got {delete_resp.status_code}: {delete_resp.text}"

    # Step 5: Verify the response JSON contains the expected detail message
    delete_json = delete_resp.json()
    assert "detail" in delete_json, f"Response JSON should contain 'detail' field, got: {delete_json}"
    assert delete_json["detail"] == "The user doesn't have enough privileges", \
        f"Expected detail 'The user doesn't have enough privileges', got: {delete_json['detail']}"

    # Step 6: Verify the second user still exists by logging in as that user
    login2_resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={
            "username": email2,
            "password": password
        }
    )
    assert login2_resp.status_code == 200, f"Expected 200 for second user login after failed delete, got {login2_resp.status_code}: {login2_resp.text}"
    token2 = login2_resp.json()["access_token"]
    assert token2, "Access token for second user should not be empty"
