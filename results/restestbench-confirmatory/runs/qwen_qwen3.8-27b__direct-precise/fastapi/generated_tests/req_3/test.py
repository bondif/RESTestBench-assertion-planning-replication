import pytest
import requests
import uuid


def test_read_non_existent_item_as_superuser():
    """
    Test that reading a non-existent item as a superuser returns 404 with 'Item not found' detail.
    """
    base_url = "http://localhost:8000"
    
    # Step 1: Login as superuser to get access token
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
    
    # Step 2: Attempt to read a non-existent item using a random UUID
    non_existent_item_id = str(uuid.uuid4())
    item_url = f"{base_url}/api/v1/items/{non_existent_item_id}"
    
    headers = {
        "Authorization": f"Bearer {access_token}"
    }
    
    item_response = requests.get(item_url, headers=headers)
    
    # Step 3: Verify the response status code is 404
    assert item_response.status_code == 404, f"Expected status code 404, but got {item_response.status_code}"
    
    # Step 4: Verify the response body contains a 'detail' field with the value 'Item not found'
    response_body = item_response.json()
    assert "detail" in response_body, f"Response body does not contain 'detail' field: {response_body}"
    assert response_body["detail"] == "Item not found", f"Expected detail to be 'Item not found', but got '{response_body['detail']}'"
