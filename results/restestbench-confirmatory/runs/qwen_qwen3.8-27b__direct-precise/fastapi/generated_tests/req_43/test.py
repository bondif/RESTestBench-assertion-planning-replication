import pytest
import requests


def test_superuser_cannot_delete_themselves():
    base_url = "http://localhost:8000"
    
    # Step 1: Authenticate as superuser to obtain access token
    login_url = f"{base_url}/api/v1/login/access-token"
    login_data = {
        "username": "admin@example.com",
        "password": "password123"
    }
    login_response = requests.post(login_url, data=login_data)
    assert login_response.status_code == 200, f"Login failed with status {login_response.status_code}: {login_response.text}"
    
    token_data = login_response.json()
    assert "access_token" in token_data, "Access token not found in login response"
    access_token = token_data["access_token"]
    
    # Step 2: Retrieve current authenticated user's details to obtain user's id
    me_url = f"{base_url}/api/v1/users/me"
    headers = {
        "Authorization": f"Bearer {access_token}"
    }
    me_response = requests.get(me_url, headers=headers)
    assert me_response.status_code == 200, f"Failed to get current user with status {me_response.status_code}: {me_response.text}"
    
    user_data = me_response.json()
    assert "id" in user_data, "User id not found in response"
    user_id = user_data["id"]
    
    # Step 3: Attempt to delete the user by id using the same superuser access token
    delete_url = f"{base_url}/api/v1/users/{user_id}"
    delete_response = requests.delete(delete_url, headers=headers)
    
    # Step 4: Verify the response status is 403
    assert delete_response.status_code == 403, f"Expected status 403 but got {delete_response.status_code}: {delete_response.text}"
    
    # Step 5: Verify the response JSON 'detail' field equals 'Super users are not allowed to delete themselves'
    response_json = delete_response.json()
    assert "detail" in response_json, "Detail field not found in response"
    assert response_json["detail"] == "Super users are not allowed to delete themselves", \
        f"Expected detail 'Super users are not allowed to delete themselves' but got '{response_json['detail']}'"
