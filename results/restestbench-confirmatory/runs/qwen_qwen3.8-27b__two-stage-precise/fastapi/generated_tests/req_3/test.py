import requests
import uuid
import pytest

BASE_URL = "http://localhost:8000"


def test_read_nonexistent_item_as_superuser():
    # Step 1: Authenticate as superuser
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_data = {
        "username": "admin@example.com",
        "password": "password123"
    }
    login_response = requests.post(login_url, data=login_data)
    assert login_response.status_code == 200, f"Login failed with status {login_response.status_code}"
    
    token_data = login_response.json()
    access_token = token_data.get("access_token")
    assert access_token is not None, "Access token not found in login response"

    # Step 2: Attempt to read a non-existent item
    # Generate a random UUID that is highly unlikely to exist
    non_existent_id = str(uuid.uuid4())
    item_url = f"{BASE_URL}/api/v1/items/{non_existent_id}"
    
    headers = {
        "Authorization": f"Bearer {access_token}"
    }
    
    response = requests.get(item_url, headers=headers)

    # Assertions based on planned_assertions
    # 1. The response status code is 404.
    assert response.status_code == 404, f"Expected status code 404, but got {response.status_code}"
    
    # 2. The response body contains a 'detail' field.
    # 3. The value of the 'detail' field is 'Item not found'.
    try:
        body = response.json()
    except ValueError:
        pytest.fail("Response body is not valid JSON")
        
    assert "detail" in body, "Response body does not contain a 'detail' field"
    assert body["detail"] == "Item not found", f"Expected detail to be 'Item not found', but got '{body['detail']}'"
