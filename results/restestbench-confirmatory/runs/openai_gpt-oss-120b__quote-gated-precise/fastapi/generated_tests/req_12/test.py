import requests

BASE_URL = "http://localhost:8000"


def test_superuser_login_and_me():
    # Step 1: Obtain an access token using superuser credentials
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_payload = {
        "username": "admin@example.com",
        "password": "password123",
    }
    login_response = requests.post(login_url, data=login_payload)

    # Extract the token from the login response (no assertions per the empty planned_assertions)
    token_data = login_response.json()
    access_token = token_data.get("access_token", "")

    # Step 2: Call the protected endpoint using the obtained token
    me_url = f"{BASE_URL}/api/v1/users/me"
    headers = {"Authorization": f"Bearer {access_token}"}
    me_response = requests.get(me_url, headers=headers)

    # The test does not assert on response contents because the planned_assertions list is empty.
    # It simply exercises the login flow and the protected endpoint.
    # Any unexpected exception will cause the test to fail.
