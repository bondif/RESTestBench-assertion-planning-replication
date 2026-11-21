import pytest
import requests

BASE_URL = "http://localhost:5000"


def test_get_todos_without_authorization_returns_401():
    """
    Verify that calling GET /todos without an Authorization header
    returns a 401 Unauthorized response.
    """
    url = f"{BASE_URL}/todos"
    response = requests.get(url)

    # Planned assertion
    assert response.status_code == 401
