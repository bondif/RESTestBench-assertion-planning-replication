import pytest
import requests


def test_register_and_login():
    base_url = "http://localhost:5000"
    email = "testuser@example.com"
    password = "SecureP@ss123"

    # Step 1: Register a new user
    register_url = f"{base_url}/users/register"
    register_payload = {
        "email": email,
        "password": password
    }

    register_response = requests.post(register_url, json=register_payload)

    # Verify registration response status is 200 OK
    assert register_response.status_code == 200, (
        f"Expected status code 200 for registration, but got {register_response.status_code}. "
        f"Response body: {register_response.text}"
    )

    # Step 2: Login with the same credentials
    login_url = f"{base_url}/users/login"
    login_payload = {
        "email": email,
        "password": password
    }

    login_response = requests.post(login_url, json=login_payload)

    # Verify login response status is 200 OK
    assert login_response.status_code == 200, (
        f"Expected status code 200 for login, but got {login_response.status_code}. "
        f"Response body: {login_response.text}"
    )

    # Verify the response contains a token
    try:
        login_data = login_response.json()
    except ValueError:
        pytest.fail(f"Login response is not valid JSON: {login_response.text}")

    # Check that accessToken is present and is a non-empty string
    assert "accessToken" in login_data, (
        f"Expected 'accessToken' in login response, but got keys: {list(login_data.keys())}. "
        f"Response body: {login_data}"
    )

    assert isinstance(login_data["accessToken"], str), (
        f"Expected 'accessToken' to be a string, but got {type(login_data['accessToken'])}"
    )

    assert len(login_data["accessToken"]) > 0, (
        f"Expected 'accessToken' to be a non-empty string, but got empty string"
    )
