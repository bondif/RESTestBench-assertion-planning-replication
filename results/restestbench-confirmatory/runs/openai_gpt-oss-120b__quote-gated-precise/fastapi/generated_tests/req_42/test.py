import uuid

import pytest
import requests

BASE_URL = "http://localhost:8000"


def test_delete_nonexistent_user_as_superuser():
    # Step 1: Authenticate as the existing superuser to obtain an access token
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_payload = {
        "username": "admin@example.com",
        "password": "password123",
    }
    login_response = requests.post(login_url, data=login_payload)
    # No explicit assertions; we assume the service returns a JSON with an access token
    token = login_response.json().get("access_token", "")

    # Step 2: Attempt to delete a user that does not exist
    nonexistent_user_id = str(uuid.uuid4())
    delete_url = f"{BASE_URL}/api/v1/users/{nonexistent_user_id}"
    headers = {"Authorization": f"Bearer {token}"}
    delete_response = requests.delete(delete_url, headers=headers)

    # No assertions are made here because the planned_assertions list is empty.
    # The test simply exercises the endpoint without checking the outcome.
    # Any unexpected exception will cause the test to fail.
