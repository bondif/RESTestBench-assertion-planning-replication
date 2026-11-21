import pytest
import requests


def test_get_todos_without_auth_returns_401():
    """
    Test that calling GET /todos without an Authorization header returns 401 Unauthorized.
    """
    url = "http://localhost:5000/todos"
    
    # Make the request without any Authorization header
    response = requests.get(url)
    
    # Assert the response status code is 401
    assert response.status_code == 401, f"Expected status code 401, but got {response.status_code}"
