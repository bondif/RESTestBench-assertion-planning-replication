import uuid

import pytest
import requests


BASE_URL = "http://localhost:8000"


def test_register_user_and_invalid_login():
    # ----- Register a new user -----
    email = f"test-{uuid.uuid4()}@example.com"
    password = "StrongPass123"  # meets the password schema requirements

    register_resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json={"email": email, "password": password},
    )
    # A new user can be registered
    assert register_resp.status_code == 200

    # ----- Attempt to log in with an incorrect password -----
    login_payload = {
        "username": email,          # the email used during registration
        "password": "WrongPassword",  # deliberately incorrect
    }

    login_resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data=login_payload,  # form‑urlencoded as required by the spec
    )

    # The response status code is 400
    assert login_resp.status_code == 400

    # The detail message is 'Incorrect email or password'
    detail = login_resp.json().get("detail")
    assert detail == "Incorrect email or password"
