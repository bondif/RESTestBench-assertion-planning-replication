import uuid

import requests

BASE_URL = "http://localhost:8000"


def test_register_user():
    """
    Exercise the user registration endpoint (/api/v1/users/signup).
    The test does not assert on the response because the planned_assertions list is empty.
    """
    # Generate a unique email address for each test run
    email = f"test-{uuid.uuid4()}@example.com"

    payload = {
        "email": email,
        "password": "Password123!",  # meets the minLength=8 requirement
        # "full_name" is optional and omitted
    }

    # Perform the registration request
    requests.post(f"{BASE_URL}/api/v1/users/signup", json=payload)
