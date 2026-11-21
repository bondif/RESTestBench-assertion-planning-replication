import requests
import pytest

BASE_URL = "http://localhost:8000"


def test_item_creation_rejects_title_longer_than_255_chars():
    # Setup: get an access token
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_data = {
        "username": "admin@example.com",
        "password": "admin12345"
    }
    login_response = requests.post(login_url, data=login_data)
    assert login_response.status_code == 200, "Failed to login"
    token = login_response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # Create a title with exactly 256 characters
    long_title = "a" * 256
    assert len(long_title) == 256

    # Attempt to create an item with the long title
    create_item_url = f"{BASE_URL}/api/v1/items/"
    payload = {
        "title": long_title
    }
    response = requests.post(create_item_url, json=payload, headers=headers)

    # Assertions based on planned_assertions
    # 1. POST /api/v1/items/ with a title of exactly 256 characters should return a 422 status code.
    assert response.status_code == 422, f"Expected 422 status code, got {response.status_code}"

    # 2. The response body for a rejected item creation with a 256-character title should contain a validation error detail indicating the title is too long.
    response_json = response.json()
    assert "detail" in response_json, "Response body should contain 'detail'"
    details = response_json["detail"]
    assert isinstance(details, list), "Detail should be a list"
    
    # Check if any of the validation errors relate to the title being too long
    found_title_error = False
    for error in details:
        loc = error.get("loc", [])
        msg = error.get("msg", "")
        # Check if the error is for the 'title' field and mentions length
        if "title" in loc and ("too long" in msg.lower() or "max_length" in msg.lower() or "255" in msg):
            found_title_error = True
            break
    
    assert found_title_error, f"Expected a validation error indicating the title is too long, but got: {details}"
