import pytest
import requests
import uuid
import random
import string


def generate_random_string(length=10):
    return ''.join(random.choices(string.ascii_letters + string.digits, k=length))


def test_register_user_with_existing_superuser_email():
    """
    Test that attempting to register a user with the existing superuser email
    'admin@example.com' returns a 400 status code with the appropriate error message.
    """
    base_url = "http://localhost:8000"
    endpoint = f"{base_url}/api/v1/users/signup"
    
    # Generate random password and full name
    random_password = f"Test{generate_random_string(8)}!"  # Ensure it meets min length 8
    random_full_name = f"Test User {generate_random_string(5)}"
    
    # Prepare the request payload
    payload = {
        "email": "admin@example.com",
        "password": random_password,
        "full_name": random_full_name
    }
    
    # Make the POST request
    response = requests.post(endpoint, json=payload)
    
    # Verify the response status is 400
    assert response.status_code == 400, f"Expected status code 400, but got {response.status_code}"
    
    # Verify the response body field 'detail' equals the expected message
    response_data = response.json()
    assert "detail" in response_data, "Response body does not contain 'detail' field"
    assert response_data["detail"] == "The user with this email already exists in the system", \
        f"Expected detail message 'The user with this email already exists in the system', but got '{response_data['detail']}'"
