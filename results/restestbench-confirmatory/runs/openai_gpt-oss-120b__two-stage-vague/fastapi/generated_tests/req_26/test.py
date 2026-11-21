import pytest
import requests

BASE_URL = "http://localhost:8000"
PRIVATE_USERS_ENDPOINT = f"{BASE_URL}/api/v1/private/users/"

@pytest.mark.parametrize(
    "payload",
    [
        {
            "email": "admin@example.com",
            "password": "password123",
            "full_name": "Admin User",
        }
    ],
)
def test_duplicate_private_user_creation(payload):
    """
    Verify that creating a user via the private endpoint succeeds the first time
    and fails with a validation error on a duplicate attempt.
    """
    # First creation should succeed (HTTP 200)
    first_resp = requests.post(PRIVATE_USERS_ENDPOINT, json=payload)
    assert first_resp.status_code == 200

    # Second creation with the same email should be rejected (HTTP 422)
    second_resp = requests.post(PRIVATE_USERS_ENDPOINT, json=payload)
    assert second_resp.status_code == 422
