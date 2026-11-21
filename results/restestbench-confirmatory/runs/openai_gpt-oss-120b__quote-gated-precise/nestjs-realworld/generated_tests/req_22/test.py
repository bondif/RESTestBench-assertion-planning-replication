import requests

BASE_URL = "http://localhost:3000/api"


def test_profile_data_retrieval():
    # 1. Register a new user
    register_payload = {
        "user": {
            "username": "profilebiouser1",
            "email": "profilebiouser1@test.com",
            "password": "pass123"
        }
    }
    reg_resp = requests.post(f"{BASE_URL}/users", json=register_payload)
    reg_resp.raise_for_status()  # ensure request succeeded

    # 2. Log in to obtain an authentication token
    login_payload = {
        "user": {
            "email": "profilebiouser1@test.com",
            "password": "pass123"
        }
    }
    login_resp = requests.post(f"{BASE_URL}/users/login", json=login_payload)
    login_resp.raise_for_status()
    token = login_resp.json()["user"]["token"]
    auth_headers = {"Authorization": f"Token {token}"}

    # 3. Update the user's profile (bio and image) via PUT /user
    update_payload = {
        "user": {
            "bio": "This is my bio text",
            "image": "https://example.com/avatar.jpg"
        }
    }
    update_resp = requests.put(f"{BASE_URL}/user", json=update_payload, headers=auth_headers)
    update_resp.raise_for_status()

    # 4. Retrieve the profile via GET /profiles/{username}
    profile_resp = requests.get(f"{BASE_URL}/profiles/profilebiouser1")
    profile_resp.raise_for_status()

    # No explicit assertions are made beyond ensuring each request succeeded,
    # as the planned_assertions list is empty.
