import requests
import pytest

BASE_URL = "http://localhost:5000"


def test_get_todos_without_auth_returns_401():
    """
    Verify that accessing the /todos endpoint without authentication
    returns a 401 Unauthorized response.
    """
    response = requests.get(f"{BASE_URL}/todos")
    assert response.status_code == 401, (
        f"Expected status code 401 Unauthorized, got {response.status_code}"
    )
