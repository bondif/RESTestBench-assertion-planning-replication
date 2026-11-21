import requests

BASE_URL = "http://localhost:8000"


def test_create_and_list_items():
    # 1. Authenticate as superuser and obtain an access token
    token_resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={
            "username": "admin@example.com",
            "password": "password123",
        },
    )
    token_data = token_resp.json()
    access_token = token_data.get("access_token", "")

    auth_headers = {"Authorization": f"Bearer {access_token}"}

    # 2. Create the first item
    item1_payload = {"title": "Test Item 1", "description": "First test item"}
    requests.post(
        f"{BASE_URL}/api/v1/items/",
        json=item1_payload,
        headers=auth_headers,
    )

    # 3. Create the second item
    item2_payload = {"title": "Test Item 2", "description": "Second test item"}
    requests.post(
        f"{BASE_URL}/api/v1/items/",
        json=item2_payload,
        headers=auth_headers,
    )

    # 4. Retrieve the list of items
    requests.get(
        f"{BASE_URL}/api/v1/items/",
        headers=auth_headers,
    )
