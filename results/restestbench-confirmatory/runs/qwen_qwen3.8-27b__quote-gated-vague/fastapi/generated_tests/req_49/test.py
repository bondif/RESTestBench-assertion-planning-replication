import requests
import pytest

BASE_URL = "http://localhost:8000"

def test_user_registration_rejects_full_name_256_chars():
    """
    Test that user registration rejects a full_name field that is exactly 256 characters long.
    """
    # Create a full_name that is exactly 256 characters long
    full_name_256 = "a" * 256
    
    # Prepare the request payload
    payload = {
        "email": "test_user_256@example.com",
        "password": "testpass123",
        "full_name": full_name_256
    }
    
    # Send the POST request to the user registration endpoint
    response = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json=payload
    )
    
    # Assert that the response status code is 422 (Validation Error)
    assert response.status_code == 422, f"Expected status code 422, but got {response.status_code}"
    
    # Optionally, we can also check that the response contains validation error details
    response_data = response.json()
    assert "detail" in response_data, "Response should contain 'detail' field for validation errors"
    assert isinstance(response_data["detail"], list), "'detail' field should be a list"
    assert len(response_data["detail"]) > 0, "There should be at least one validation error"
