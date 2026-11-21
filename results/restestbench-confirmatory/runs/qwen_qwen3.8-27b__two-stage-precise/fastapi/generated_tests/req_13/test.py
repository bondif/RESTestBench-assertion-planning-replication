import requests
import uuid
import pytest

BASE_URL = "http://localhost:8000"


def test_login_with_incorrect_password_returns_400():
    # Generate a unique email to avoid conflicts
    unique_id = str(uuid.uuid4())
    email = f"test_{unique_id}@example.com"
    correct_password = "correct_password_123"
    incorrect_password = "wrong_password_456"

    # Step 1: Register a new user
    register_payload = {
        "email": email,
        "password": correct_password,
        "full_name": "Test User"
    }
    register_response = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json=register_payload
    )
    
    # Structural precondition: registration should succeed for the test to proceed
    assert register_response.status_code == 200, f"Registration failed with status {register_response.status_code}: {register_response.text}"

    # Step 2: Attempt to login with the registered email but an incorrect password
    login_data = {
        "grant_type": "password",
        "username": email,
        "password": incorrect_password
    }
    login_response = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data=login_data
    )

    # Planned Assertion 1: The response status code from the login attempt with an incorrect password is 400.
    assert login_response.status_code == 400, f"Expected status code 400, but got {login_response.status_code}"

    # Planned Assertion 2: The detail message in the response body is 'Incorrect email or password'.
    response_json = login_response.json()
    assert "detail" in response_json, "Response body does not contain 'detail' field"
    assert response_json["detail"] == "Incorrect email or password", f"Expected detail 'Incorrect email or password', but got '{response_json['detail']}'"
