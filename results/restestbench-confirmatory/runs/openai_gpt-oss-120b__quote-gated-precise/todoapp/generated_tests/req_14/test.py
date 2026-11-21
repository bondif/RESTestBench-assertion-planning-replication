import requests
import pytest

BASE_URL = "http://localhost:5000"


def test_get_todos_without_auth_returns_401():
    """
    Verify that calling GET /todos without an Authorization header
    returns a 401 Unauthorized response.
    """
    url = f"{BASE_URL}/todos"
    response = requests.get(url)  # No Authorization header provided

    assert response.status_code == 401
