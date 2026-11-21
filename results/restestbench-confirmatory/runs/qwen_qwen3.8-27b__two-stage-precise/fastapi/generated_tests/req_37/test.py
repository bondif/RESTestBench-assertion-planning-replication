import uuid
import requests
import pytest

BASE_URL = "http://localhost:8000"


def test_update_nonexistent_user_returns_404():
    # Step 1: Authenticate as superuser
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_data = {
        "username": "admin@example.com",
        "password": "password123"
    }
    login_response = requests.post(login_url, data=login_data)
    
    # Assertion 1: Login returns 200
    assert login_response.status_code == 200, f"Expected 200, got {login_response.status_code}"
    
    # Assertion 2: Response contains non-empty access_token
    login_body = login_response.json()
    assert "access_token" in login_body, "access_token not found in login response"
    access_token = login_body["access_token"]
    assert isinstance(access_token, str) and len(access_token) > 0, "access_token is empty or not a string"
    
    # Step 2: Attempt to update a non-existent user
    user_id = str(uuid.uuid4())
    update_url = f"{BASE_URL}/api/v1/users/{user_id}"
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }
    payload = {
        "full_name": "Updated_full_name"
    }
    
    update_response = requests.patch(update_url, headers=headers, json=payload)
    
    # Assertion 3: Update returns 404
    assert update_response.status_code == 404, f"Expected 404, got {update_response.status_code}"
    
    # Assertion 4: Response body contains specific detail message
    update_body = update_response.json()
    assert "detail" in update_body, "detail field not found in update response"
    assert update_body["detail"] == "The user with this id does not exist in the system", \
        f"Expected detail 'The user with this id does not exist in the system', got '{update_body['detail']}'"
