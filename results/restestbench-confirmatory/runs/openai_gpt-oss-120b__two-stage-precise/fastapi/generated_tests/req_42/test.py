import uuid

import pytest
import requests


BASE_URL = "http://localhost:8000"


@pytest.fixture(scope="module")
def superuser_token():
    """Obtain an access token for the existing superuser."""
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    payload = {
        "username": "admin@example.com",
        "password": "password123",
    }
    response = requests.post(login_url, data=payload)
    # Assertion from planned_assertions
    assert response.status_code == 200
    json_body = response.json()
    assert "access_token" in json_body
    return json_body["access_token"]


def test_delete_nonexistent_user_returns_404(superuser_token):
    """Delete a user that does not exist and verify the 404 response."""
    random_user_id = uuid.uuid4()
    delete_url = f"{BASE_URL}/api/v1/users/{random_user_id}"
    headers = {"Authorization": f"Bearer {superuser_token}"}
    response = requests.delete(delete_url, headers=headers)

    # Assertions from planned_assertions
    assert response.status_code == 404
    json_body = response.json()
    assert json_body.get("detail") == "User not found"
