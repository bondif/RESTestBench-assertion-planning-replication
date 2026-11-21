import requests
import uuid


def test_register_user_with_existing_email_rejected():
    base_url = "http://localhost:8000"
    unique_email = f"test_{uuid.uuid4().hex}@example.com"
    password = "password123"
    full_name = "Test User"

    # First, register a new user with a unique email
    register_payload = {
        "email": unique_email,
        "password": password,
        "full_name": full_name
    }
    response = requests.post(f"{base_url}/api/v1/users/signup", json=register_payload)
    assert response.status_code == 200, f"Initial registration failed with status {response.status_code}"

    # Now, attempt to register another user with the same email
    duplicate_payload = {
        "email": unique_email,
        "password": password,
        "full_name": "Another User"
    }
    duplicate_response = requests.post(f"{base_url}/api/v1/users/signup", json=duplicate_payload)

    # Assert that the duplicate registration is rejected with a non-2xx status code
    assert duplicate_response.status_code >= 400, f"Expected non-2xx status code, got {duplicate_response.status_code}"

    # Assert that the response body does not contain a successfully created user object
    try:
        response_data = duplicate_response.json()
        # Check if the response contains a user object (which would indicate success)
        if "id" in response_data and "email" in response_data:
            assert False, "Response body contains a successfully created user object"
    except ValueError:
        # If the response is not JSON, it's definitely not a user object
        pass
