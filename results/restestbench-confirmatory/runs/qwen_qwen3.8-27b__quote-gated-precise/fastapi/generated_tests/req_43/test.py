import pytest
import requests

BASE_URL = "http://localhost:8000"


def test_superuser_cannot_delete_themselves():
    # Step 1: Authenticate as the existing superuser to obtain an access token
    login_response = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={
            "username": "admin@example.com",
            "password": "password123",
        },
    )
    assert login_response.status_code == 200, f"Login failed: {login_response.text}"
    token_data = login_response.json()
    access_token = token_data["access_token"]

    # Step 2: Retrieve the current authenticated user's details and obtain the user's id
    me_response = requests.get(
        f"{BASE_URL}/api/v1/users/me",
        headers={"Authorization": f"Bearer {access_token}"},
    )
    assert me_response.status_code == 200, f"Failed to get current user: {me_response.text}"
    user_data = me_response.json()
    user_id = user_data["id"]

    # Step 3: Attempt to delete the user by id using the same superuser access token
    delete_response = requests.delete(
        f"{BASE_URL}/api/v1/users/{user_id}",
        headers={"Authorization": f"Bearer {access_token}"},
    )

    # Planned assertions:
    # 1. The response status code for the delete request is 403.
    assert delete_response.status_code == 403, f"Expected 403, got {delete_response.status_code}"

    # 2. The 'detail' field in the response JSON equals 'Super users are not allowed to delete themselves'.
    delete_json = delete_response.json()
    assert delete_json["detail"] == "Super users are not allowed to delete themselves", (
        f"Expected detail 'Super users are not allowed to delete themselves', got {delete_json['detail']}"
    )
