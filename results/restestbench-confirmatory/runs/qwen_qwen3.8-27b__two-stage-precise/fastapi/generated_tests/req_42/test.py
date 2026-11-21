import uuid
import requests
import pytest

BASE_URL = "http://localhost:8000"


def test_delete_nonexistent_user_returns_404():
    # Step 1: Authenticate as superuser to obtain an access token
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_data = {
        "username": "admin@example.com",
        "password": "password123",
        "grant_type": "password"
    }
    login_response = requests.post(login_url, data=login_data)

    # Assert login response status code is 200
    assert login_response.status_code == 200

    # Assert login response JSON body contains 'access_token' field
    login_json = login_response.json()
    assert "access_token" in login_json
    access_token = login_json["access_token"]

    # Step 2: Attempt to delete a user by a newly generated random UUID (non-existent user)
    random_user_id = str(uuid.uuid4())
    delete_url = f"{BASE_URL}/api/v1/users/{random_user_id}"
    headers = {
        "Authorization": f"Bearer {access_token}"
    }
    delete_response = requests.delete(delete_url, headers=headers)

    # Assert delete user response status code is 404
    assert delete_response.status_code == 404

    # Assert delete user response JSON body contains 'detail' field
    delete_json = delete_response.json()
    assert "detail" in delete_json

    # Assert the value of the 'detail' field is 'User not found'
    assert delete_json["detail"] == "User not found"
