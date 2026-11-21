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
    # We don't assert on the create response status per planned_assertions, but we need the user to exist for login.
    # If creation fails, the subsequent login assertions will fail, which is acceptable for this test structure.

    # Step 2: Login with correct credentials
    login_payload_correct = {
        "user": {
            "email": "logintest1@test.com",
            "password": "correctpass123"
        }
    }
    login_resp_correct = requests.post(f"{BASE_URL}/users/login", json=login_payload_correct)

    # Assertion 1: POST /users/login with correct credentials returns status code 201
    assert login_resp_correct.status_code == 201

    # Assertion 2: POST /users/login with correct credentials returns a 'user' object in the response
    data = login_resp_correct.json()
    assert "user" in data

    user_obj = data["user"]

    # Assertion 3: The 'user' object in the successful login response has an email matching 'logintest1@test.com'
    assert user_obj["email"] == "logintest1@test.com"

    # Assertion 4: The 'user' object in the successful login response has a username matching 'logintest1'
    assert user_obj["username"] == "logintest1"

    # Assertion 5: The 'user' object in the successful login response contains a non-empty 'token' field
    assert "token" in user_obj
    assert user_obj["token"] != ""

    # Step 3: Login with incorrect password
    login_payload_wrong = {
        "user": {
            "email": "logintest1@test.com",
            "password": "wrongpass456"
        }
    }
    login_resp_wrong = requests.post(f"{BASE_URL}/users/login", json=login_payload_wrong)

    # Assertion 6: POST /users/login with incorrect password returns status code 401
    assert login_resp_wrong.status_code == 401
