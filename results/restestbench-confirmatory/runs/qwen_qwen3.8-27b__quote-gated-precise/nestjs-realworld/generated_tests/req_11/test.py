import requests
import pytest

BASE_URL = "http://localhost:3000/api"


def test_login_with_correct_and_wrong_password():
    # Step 1: Create a user
    create_user_payload = {
        "user": {
            "username": "logintest1",
            "email": "logintest1@test.com",
            "password": "correctpass123"
        }
    }
    create_resp = requests.post(f"{BASE_URL}/users", json=create_user_payload)
    # We don't assert on create response status per planned_assertions, but we need the user to exist for login.
    # If creation fails, login will likely fail too, but the test is about login behavior.
    # However, to ensure the test is meaningful, we assume creation succeeds or we proceed to login.
    # The requirement says "Create a user... Then POST /users/login".
    
    # Step 2: Login with correct credentials
    login_payload_correct = {
        "user": {
            "email": "logintest1@test.com",
            "password": "correctpass123"
        }
    }
    login_resp_correct = requests.post(f"{BASE_URL}/users/login", json=login_payload_correct)
    
    # Assertion 1: Response status code is 201
    assert login_resp_correct.status_code == 201, f"Expected 201, got {login_resp_correct.status_code}"
    
    # Assertion 2: Response body contains a 'user' object
    data = login_resp_correct.json()
    assert "user" in data, "Response does not contain 'user' object"
    
    user_obj = data["user"]
    
    # Assertion 3: 'user' object has matching email
    assert user_obj.get("email") == "logintest1@test.com", f"Email mismatch: {user_obj.get('email')}"
    
    # Assertion 4: 'user' object has matching username
    assert user_obj.get("username") == "logintest1", f"Username mismatch: {user_obj.get('username')}"
    
    # Assertion 5: 'user' object contains a valid token
    token = user_obj.get("token")
    assert token is not None and isinstance(token, str) and len(token) > 0, "Token is missing or invalid"
    
    # Step 3: Login with wrong password
    login_payload_wrong = {
        "user": {
            "email": "logintest1@test.com",
            "password": "wrongpass456"
        }
    }
    login_resp_wrong = requests.post(f"{BASE_URL}/users/login", json=login_payload_wrong)
    
    # Assertion 6: Response status code is 401
    assert login_resp_wrong.status_code == 401, f"Expected 401, got {login_resp_wrong.status_code}"
