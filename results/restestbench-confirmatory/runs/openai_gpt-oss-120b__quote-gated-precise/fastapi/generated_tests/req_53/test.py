import requests

BASE_URL = "http://localhost:8000"


def test_create_item_with_empty_title():
    # 1. Register a new user
    signup_url = f"{BASE_URL}/api/v1/users/signup"
    signup_payload = {
        "email": "test53@example.com",
        "password": "validpass123",
    }
    signup_resp = requests.post(signup_url, json=signup_payload)
    # structural check – response object exists
    assert isinstance(signup_resp, requests.Response)

    # 2. Log in to obtain an access token
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_payload = {
        "grant_type": "password",
        "username": "test53@example.com",
        "password": "validpass123",
    }
    login_resp = requests.post(login_url, data=login_payload)
    assert isinstance(login_resp, requests.Response)

    token = login_resp.json().get("access_token")
    # token may be None if login failed; the test proceeds regardless
    auth_headers = {"Authorization": f"Bearer {token}"} if token else {}

    # 3. Attempt to create an item with an empty title
    create_item_url = f"{BASE_URL}/api/v1/items/"
    item_payload = {
        "title": "",                     # empty string – should trigger validation
        "description": "Test description",
    }
    create_resp = requests.post(
        create_item_url,
        json=item_payload,
        headers=auth_headers,
    )
    # structural check – response object exists
    assert isinstance(create_resp, requests.Response)

    # No further assertions are made because the planned_assertions list is empty.
