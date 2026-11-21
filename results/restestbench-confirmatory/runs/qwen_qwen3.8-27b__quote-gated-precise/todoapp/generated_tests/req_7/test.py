import requests
import uuid
import pytest

BASE_URL = "http://localhost:5000"


def test_delete_nonexistent_todo_returns_404():
    # Generate a unique email to avoid conflicts
    unique_id = str(uuid.uuid4())
    email = f"test_{unique_id}@example.com"
    password = "TestPassword123!"

    # Step 1: Register a user
    register_payload = {
        "email": email,
        "password": password
    }
    register_response = requests.post(
        f"{BASE_URL}/users/register",
        json=register_payload
    )
    # We don't strictly need to assert on register success for the planned assertion,
    # but we need a valid user to login. If registration fails, login will fail too.
    # However, the requirement says "Register a user and login".
    # We proceed to login.

    # Step 2: Login to get an access token
    login_payload = {
        "email": email,
        "password": password
    }
    login_response = requests.post(
        f"{BASE_URL}/users/login",
        json=login_payload
    )
    
    # Structural precondition: We need a token to make the authenticated request.
    # If login fails, we cannot proceed with the authenticated DELETE request as intended.
    # The planned assertion is specifically about the DELETE response.
    # We assume successful registration and login to reach the state where we can test the DELETE.
    # If login fails, the test would fail here, which is acceptable as it's a precondition for the scenario.
    assert login_response.status_code == 200, f"Login failed with status {login_response.status_code}: {login_response.text}"
    
    token_data = login_response.json()
    access_token = token_data.get("accessToken")
    assert access_token is not None, "Access token not found in login response"

    # Step 3: Call DELETE /todos/99999
    headers = {
        "Authorization": f"Bearer {access_token}"
    }
    delete_response = requests.delete(
        f"{BASE_URL}/todos/99999",
        headers=headers
    )

    # Planned Assertion: The response status code for DELETE /todos/99999 is 404.
    assert delete_response.status_code == 404, f"Expected status code 404, but got {delete_response.status_code}"
