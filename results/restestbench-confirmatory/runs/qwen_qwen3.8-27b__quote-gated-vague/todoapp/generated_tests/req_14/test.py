import pytest
import requests


def test_get_todos_without_authentication_returns_401():
    """
    Test that accessing todos without authentication returns 401 Unauthorized.
    """
    base_url = "http://localhost:5000"
    endpoint = f"{base_url}/todos"

    # Make a GET request to the todos endpoint without any authentication
    response = requests.get(endpoint)

    # Assert that the response status code is 401 Unauthorized
    assert response.status_code == 401, f"Expected 401 status code, but got {response.status_code}"
