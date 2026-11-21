import requests

BASE_URL = "http://localhost:8000"


def test_superuser_auth_and_test_token():
    """
    Authenticate as the superuser and exercise the test‑token endpoint.
    No explicit outcome assertions are made because the planned_assertions
    list is empty; only structural checks needed to run the test are performed.
    """
    # 1. Obtain an access token using the login endpoint.
    token_response = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={
            "username": "admin@example.com",
            "password": "password123",
        },
    )
    # Ensure the request succeeded so we can continue.
    token_response.raise_for_status()
    token_data = token_response.json()

    # Structural precondition: the response must contain an access token.
    assert "access_token" in token_data

    # 2. Call the test‑token endpoint with the obtained token.
    headers = {"Authorization": f"Bearer {token_data['access_token']}"}
    test_response = requests.post(f"{BASE_URL}/api/v1/login/test-token", headers=headers)

    # Minimal structural check – raise an exception if the call failed.
    test_response.raise_for_status()
