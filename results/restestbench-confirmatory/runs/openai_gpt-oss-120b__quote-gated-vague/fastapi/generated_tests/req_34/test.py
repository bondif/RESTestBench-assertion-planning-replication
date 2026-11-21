import uuid

import pytest
import requests

BASE_URL = "http://localhost:8000"


@pytest.fixture
def unique_user_data():
    """Generate a unique user payload for registration."""
    unique_id = uuid.uuid4()
    return {
        "email": f"test-{unique_id}@example.com",
        "password": "StrongPass123!",  # meets min length 8
        # "full_name" is optional
    }


def test_register_user(unique_user_data):
    """
    Confirm registering a new user works as expected.

    The only asserted behavior, per the planned assertions, is that the
    registration request succeeds (HTTP 200).
    """
    url = f"{BASE_URL}/api/v1/users/signup"
    response = requests.post(url, json=unique_user_data)

    # Expected outcome: registration succeeds.
    assert response.status_code == 200
