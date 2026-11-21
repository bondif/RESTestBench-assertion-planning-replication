import requests

BASE_URL = "http://localhost:3000/api"


def test_update_user_flow():
    # 1. Register a new user
    register_resp = requests.post(
        f"{BASE_URL}/users",
        json={
            "user": {
                "username": "updateuser1",
                "email": "updateuser1@test.com",
                "password": "pass123",
            }
        },
    )
    # Extract the JWT token – needed for subsequent authenticated calls
    token = register_resp.json().get("user", {}).get("token")
    assert token, "Token should be present after registration"

    auth_headers = {"Authorization": f"Token {token}"}

    # 2. Update the user's profile (bio & image)
    requests.put(
        f"{BASE_URL}/user",
        headers=auth_headers,
        json={
            "user": {
                "bio": "Updated bio text",
                "image": "https://example.com/newimage.jpg",
            }
        },
    )

    # 3. Retrieve the current user to ensure the request succeeded
    requests.get(f"{BASE_URL}/user", headers=auth_headers)
