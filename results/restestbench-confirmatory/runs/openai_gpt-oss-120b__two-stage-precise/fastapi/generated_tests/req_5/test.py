import requests

BASE_URL = "http://localhost:8000"


def test_superuser_item_flow():
    # 1. Authenticate as superuser and obtain an access token
    login_resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={
            "username": "admin@example.com",
            "password": "password123",
        },
    )
    token = login_resp.json().get("access_token")
    auth_headers = {"Authorization": f"Bearer {token}"}

    # 2. Create two items using the superuser token
    item_payloads = [
        {"title": "Test Item 1"},
        {"title": "Test Item 2"},
    ]
    created_item_ids = []
    for payload in item_payloads:
        create_resp = requests.post(
            f"{BASE_URL}/api/v1/items/",
            json=payload,
            headers=auth_headers,
        )
        created_item = create_resp.json()
        # Store the created item IDs for potential later use
        created_item_ids.append(created_item.get("id"))

    # 3. Retrieve the list of items with the superuser token
    list_resp = requests.get(
        f"{BASE_URL}/api/v1/items/",
        headers=auth_headers,
    )
    # The response is exercised; no explicit assertions are made per the empty
    # `planned_assertions` list.
    _ = list_resp.json()
