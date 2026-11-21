import pytest
import requests

BASE_URL = "http://localhost:5000"


def test_get_todos_unauthenticated():
    """
    Accessing the /todos endpoint without an Authorization header must return 401 Unauthorized.
    """
    url = f"{BASE_URL}/todos"
    response = requests.get(url)

    # Verify the status code is exactly 401
    assert response.status_code == 401, f"Expected 401 Unauthorized, got {response.status_code}"

    # Optionally verify that the response is JSON (if the API returns a JSON error payload)
    # This is not required by the spec but adds extra confidence.
    try:
        json_body = response.json()
        assert isinstance(json_body, dict), "Expected JSON object in response body"
    except ValueError:
        # If response is not JSON, that's acceptable as long as the status code is correct.
        pass
