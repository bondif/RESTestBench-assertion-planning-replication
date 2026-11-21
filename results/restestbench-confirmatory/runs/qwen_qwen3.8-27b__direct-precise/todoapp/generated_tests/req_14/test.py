import pytest
import requests


def test_get_todos_without_auth_returns_401():
    """
    Test that calling GET /todos without any Authorization header
    returns a 401 Unauthorized status code.
    """
    base_url = "http://localhost:5000"
    url = f"{base_url}/todos"
    
    # Make the request WITHOUT any Authorization header
    response = requests.get(url)
    
    # Verify the response status is 401 Unauthorized
    assert response.status_code == 401, (
        f"Expected status code 401, but got {response.status_code}. "
        f"Response body: {response.text}"
    )
