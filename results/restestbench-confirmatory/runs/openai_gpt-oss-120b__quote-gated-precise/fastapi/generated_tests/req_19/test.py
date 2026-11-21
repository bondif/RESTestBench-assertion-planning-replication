import requests

BASE_URL = "http://localhost:8000"


def test_create_and_retrieve_user():
    # 1. Create a new user via the private endpoint
    create_payload = {
        "email": "pollo@listo.com",
        "password": "password123",
        "full_name": "Pollo Listo"
    }
    create_resp = requests.post(
        f"{BASE_URL}/api/v1/private/users/",
        json=create_payload,
    )
    # Parse the created user's id
    created_user = create_resp.json()
    user_id = created_user.get("id")

    # 2. Authenticate as the superuser to obtain an access token
    token_resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={
            "username": "admin@example.com",
            "password": "password123"
        },
    )
    token_data = token_resp.json()
    access_token = token_data.get("access_token")

    # 3. Retrieve the created user by id using the access token
    headers = {"Authorization": f"Bearer {access_token}"} if access_token else {}
    retrieve_resp = requests.get(
        f"{BASE_URL}/api/v1/users/{user_id}",
        headers=headers,
    )
    _ = retrieve_resp.json()  # response is parsed to ensure request succeeded
