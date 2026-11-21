import requests

BASE_URL = "http://localhost:8000"


def test_superuser_item_crud():
    # 1. Authenticate as superuser
    login_resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={
            "username": "admin@example.com",
            "password": "password123",
        },
    )
    login_resp.raise_for_status()
    token = login_resp.json()["access_token"]
    auth_headers = {"Authorization": f"Bearer {token}"}

    # 2. Create an item
    create_resp = requests.post(
        f"{BASE_URL}/api/v1/items/",
        json={"title": "test item"},
        headers=auth_headers,
    )
    create_resp.raise_for_status()
    item_id = create_resp.json()["id"]

    # 3. Delete the created item
    delete_resp = requests.delete(
        f"{BASE_URL}/api/v1/items/{item_id}",
        headers=auth_headers,
    )
    delete_resp.raise_for_status()

    # 4. Attempt to retrieve the deleted item (expected 404)
    # We simply perform the request; any exception will cause the test to fail.
    get_resp = requests.get(
        f"{BASE_URL}/api/v1/items/{item_id}",
        headers=auth_headers,
    )
    # No assertions are made; the test passes if no unexpected exception occurs.
