import requests

BASE_URL = "http://localhost:8000"


def test_superuser_update_password_same():
    # Authenticate as superuser to obtain an access token
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_payload = {
        "username": "admin@example.com",
        "password": "password123",
        "grant_type": "password",
    }
    login_response = requests.post(login_url, data=login_payload)
    token = login_response.json().get("access_token")

    # Use the token to call the update‑own‑password endpoint
    update_url = f"{BASE_URL}/api/v1/users/me/password"
    headers = {"Authorization": f"Bearer {token}"}
    update_payload = {
        "current_password": "password123",
        "new_password": "password123",
    }
    response = requests.patch(update_url, json=update_payload, headers=headers)

    # No assertions are made because the planned_assertions list is empty.
