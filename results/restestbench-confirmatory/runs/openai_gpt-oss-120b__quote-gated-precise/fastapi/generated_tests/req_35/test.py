import uuid

import requests
import pytest

BASE_URL = "http://localhost:8000"
REGISTER_ENDPOINT = f"{BASE_URL}/api/v1/users/signup"
EXISTING_SUPERUSER_EMAIL = "admin@example.com"
EXPECTED_DETAIL = "The user with this email already exists in the system"


def test_register_existing_superuser_fails():
    """
    Attempt to register a user using the existing superuser email.
    Verify that the API returns a 400 status and the expected error detail.
    """
    payload = {
        "email": EXISTING_SUPERUSER_EMAIL,
        "password": uuid.uuid4().hex,          # random password
        "full_name": f"Test User {uuid.uuid4().hex}"  # random full name
    }

    response = requests.post(REGISTER_ENDPOINT, json=payload)

    # Verify the response status is 400.
    assert response.status_code == 400

    # Verify the response body field 'detail' equals the expected message.
    json_body = response.json()
    assert json_body.get("detail") == EXPECTED_DETAIL
