import pytest
import requests
import uuid


def test_delete_nonexistent_item_with_superuser_auth():
    """
    Test that deleting a non-existent item with superuser authentication
    returns a 404 status code and a 'detail' field with value 'Item not found'.
    """
    base_url = "http://localhost:8000"
    
    # Step 1: Login with superuser credentials to get access token
    login_url = f"{base_url}/api/v1/login/access-token"
    login_data = {
        "username": "admin@example.com",
        "password": "password123"
    }
    
    login_response = requests.post(login_url, data=login_data)
    assert login_response.status_code == 200, f"Login failed with status code {login_response.status_code}: {login_response.text}"
    
    token_data = login_response.json()
    assert "access_token" in token_data, "Access token not found in login response"
    access_token = token_data["access_token"]
    
    # Step 2: Attempt to delete a non-existent item using the access token
    # Generate a random UUID that is very unlikely to exist
    non_existent_item_id = str(uuid.uuid4())
    delete_url = f"{base_url}/api/v1/items/{non_existent_item_id}"
    
    headers = {
        "Authorization": f"Bearer {access_token}"
    }
    
    delete_response = requests.delete(delete_url, headers=headers)
    
    # Step 3: Verify the response status code is 404
    assert delete_response.status_code == 404, f"Expected status code 404, but got {delete_response.status_code}: {delete_response.text}"
    
    # Step 4: Verify the response body contains a 'detail' field with value 'Item not found'
    response_body = delete_response.json()
    assert "detail" in response_body, f"'detail' field not found in response body: {response_body}"
    assert response_body["detail"] == "Item not found", f"Expected 'detail' to be 'Item not found', but got '{response_body['detail']}'"
