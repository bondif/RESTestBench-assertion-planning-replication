import requests
import pytest

BASE_URL = "http://localhost:8000"


def test_signup_rejects_seven_character_password():
    """
    Test that user registration rejects passwords with 7 characters.
    """
    url = f"{BASE_URL}/api/v1/users/signup"
    payload = {
        "email": "test@example.com",
        "password": "1234567",  # 7 characters
        "full_name": "Test User"
    }

    response = requests.post(url, json=payload)

    # Assert 422 status code
    assert response.status_code == 422, f"Expected 422, got {response.status_code}"

    # Assert validation error indicating password is too short
    data = response.json()
    assert "detail" in data, "Response should contain 'detail' field"
    details = data["detail"]
    assert isinstance(details, list), "'detail' should be a list"
    
    # Check that there's a validation error related to password being too short
    password_error_found = False
    for error in details:
        loc = error.get("loc", [])
        msg = error.get("msg", "").lower()
        # Check if error is about password and mentions length/short
        if "password" in loc and ("short" in msg or "length" in msg or "min" in msg):
            password_error_found = True
            break
    
    assert password_error_found, "Expected a validation error indicating password is too short"
