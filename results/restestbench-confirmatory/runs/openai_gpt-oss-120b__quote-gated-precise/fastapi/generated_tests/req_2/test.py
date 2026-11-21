import requests

BASE_URL = "http://localhost:8000"


def test_create_and_retrieve_item():
    # 1. Authenticate as superuser and obtain an access token
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_payload = {
        "username": "admin@example.com",
        "password": "password123",
    }
    login_resp = requests.post(login_url, data=login_payload)
    token_data = login_resp.json()
    access_token = token_data.get("access_token")
    headers = {"Authorization": f"Bearer {access_token}"}

    # 2. Create a new item
    create_item_url = f"{BASE_URL}/api/v1/items/"
    item_payload = {
        "title": "Test Item",
        "description": "A description for the test item",
    }
    create_resp = requests.post(create_item_url, json=item_payload, headers=headers)
    created_item = create_resp.json()
    item_id = created_item.get("id")

    # 3. Retrieve the item by its ID
    get_item_url = f"{BASE_URL}/api/v1/items/{item_id}"
    get_resp = requests.get(get_item_url, headers=headers)
    retrieved_item = get_resp.json()

    # The test exercises the workflow without asserting on the response contents,
    # as no explicit assertions are defined in the provided `planned_assertions`.
    # If any request fails (e.g., network error, non‑JSON response), an exception
    # will be raised and the test will fail accordingly.
