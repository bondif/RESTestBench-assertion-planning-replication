```python
import pytest
import requests

BASE_URL = "http://localhost:8000"


def test_update_password_validation_error():
    # 1. Register a new user
    signup_resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json={"email": "test52@example.com", "password": "oldpass123"},
    )
    assert signup_resp.status_code == 200, f"Signup failed: {signup_resp.text}"
    signup_data = signup_resp.json()
    assert isinstance(signup_data, dict)
    assert signup_data.get("email") == "test52@example.com"
    assert "id" in signup_data

    # 2. Login to obtain an access token
    login_resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={"username": "test52@example.com", "password": "oldpass123"},
    )
    assert login_resp.status_code == 200, f"Login failed: {login_resp.text}"
    login_data = login_resp.json()
    assert isinstance(login_data, dict)
    assert "access_token" in login_data
    token = login_data["access_token"]
    assert isinstance(token, str) and token

    # 3. Attempt to update password with an invalid current_password (7 chars)
    update_resp = requests.patch(
        f"{BASE_URL}/api/v1/users/me/password",
        json={"current_password": "1234567", "new_password": "newpass123"},
        headers={"Authorization": f"Bearer {token}"},
    )
    # 4. Verify that the response is a validation error (422)
    assert (
        update_resp.status_code == 422
    ), f"Expected 422, got {update_resp.status_code}: {update_resp.text}"
    error_body = update_resp.json()
    assert isinstance(error_body, dict)
    assert "detail" in error_body
    assert isinstance(error_body["detail"], list)

    # 5. Ensure the validation error concerns the `current_password` field
    cp_errors = [
        err for err in error_body["detail"] if "current_password" in err.get
