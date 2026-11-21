import pytest
import requests


def test_delete_non_existing_user_rejected():
    base_url = "http://localhost:8000"

    # Step 1: Authenticate as admin to obtain an access token
    login_url = f"{base_url}/api/v1/login/access-token"
    login_payload = {
        "username": "admin@example.com",
        "password": "password123",
        "grant_type": "password"
    }
    login_response = requests.post(login_url, data=login_payload)
    assert login_response.status_code == 200, "Failed to authenticate as admin"
    token_data = login_response.json()
    access_token = token_data["access_token"]

    # Step 2: Attempt to delete a non-existing user
    # Use a valid UUID format that is highly unlikely to exist
    non_existing_user_id = "00000000-0000-0000-0000-000000000000"
    delete_url = f"{base_url}/api/v1/users/{non_existing_user_id}"
    headers = {
        "Authorization": f"Bearer {access_token}"
    }
    delete_response = requests.delete(delete_url, headers=headers)

    # Assertion: The request should be rejected with a non-2xx status code
    assert delete_response.status_code >= 400, (
        f"Expected a non-2xx status code for deleting a non-existing user, "
        f"but got {delete_response.status_code}"
    )
