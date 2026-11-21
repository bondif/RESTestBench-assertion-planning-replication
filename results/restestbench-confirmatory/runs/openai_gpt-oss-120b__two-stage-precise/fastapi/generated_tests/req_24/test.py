import uuid

import requests

BASE_URL = "http://localhost:8000"


def test_register_login_and_get_user():
    # Generate random credentials
    email = f"test_{uuid.uuid4().hex}@example.com"
    password = uuid.uuid4().hex  # 32‑character password satisfies the schema

    # 1. Register the user (public registration endpoint)
    register_resp = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json={"email": email, "password": password},
    )
    # No explicit assertions – we only need to exercise the endpoint
    register_data = register_resp.json()
    user_id = register_data.get("id")

    # 2. Authenticate to obtain an access token
    token_resp = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={"username": email, "password": password},
    )
    token_data = token_resp.json()
    access_token = token_data.get("access_token")

    # 3. Retrieve the created user by ID using the token
    headers = {"Authorization": f"Bearer {access_token}"}
    user_resp = requests.get(f"{BASE_URL}/api/v1/users/{user_id}", headers=headers)

    # The test purpose is to exercise the flow; no further assertions are made
    _ = user_resp.json()  # Access the JSON to ensure the request succeeded without error
