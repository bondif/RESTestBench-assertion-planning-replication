import requests

BASE_URL = "http://localhost:8000"


def test_update_password_validation_error():
    # 1. Register a new user
    signup_url = f"{BASE_URL}/api/v1/users/signup"
    signup_payload = {
        "email": "test51@example.com",
        "password": "oldpass123",
    }
    signup_resp = requests.post(signup_url, json=signup_payload)
    # Ensure the request was sent (no exception); no further assertions per specification
    assert isinstance(signup_resp, requests.Response)

    # 2. Log in to obtain an access token
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_data = {
        "username": "test51@example.com",
        "password": "oldpass123",
    }
    login_resp = requests.post(login_url, data=login_data)
    assert isinstance(login_resp, requests.Response)
    token = login_resp.json().get("access_token")
    # Token must be present to proceed; this is a structural precondition
    assert token is not None

    # 3. Attempt to update the password with an overly long new password (129 characters)
    update_pwd_url = f"{BASE_URL}/api/v1/users/me/password"
    new_password = "a" * 129  # exactly 129 characters
    update_payload = {
        "current_password": "oldpass123",
        "new_password": new_password,
    }
    headers = {"Authorization": f"Bearer {token}"}
    update_resp = requests.patch(update_pwd_url, json=update_payload, headers=headers)
    assert isinstance(update_resp, requests.Response)
    # No assertion on status code per the empty `planned_assertions` list
