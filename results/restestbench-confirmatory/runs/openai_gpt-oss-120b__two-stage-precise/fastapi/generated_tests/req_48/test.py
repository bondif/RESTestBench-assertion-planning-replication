import requests

BASE_URL = "http://localhost:8000"


def test_signup_password_exceeds_max_length():
    """
    Attempt to register a new user with a password that exceeds the allowed length.
    The API should respond with HTTP 422 (validation error).
    """
    url = f"{BASE_URL}/api/v1/users/signup"
    payload = {
        "email": "test48@example.com",
        "password": "a" * 129,  # 129 characters, exceeds the maxLength of 40
        "full_name": "Test User",
    }

    response = requests.post(url, json=payload)

    # Expected outcome per the requirement
    assert response.status_code == 422
