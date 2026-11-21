import pytest
import requests

BASE_URL = "http://localhost:5000"


def test_get_todos_unauthenticated():
    """
    Verify that accessing GET /todos without an Authorization header
    returns a 401 Unauthorized response.
    """
    url = f"{BASE_URL}/todos"

    # Perform the request without any Authorization header
    response = requests.get(url)

    # Assert the exact expected status code
    assert response.status_code == 401, f"Expected 401 Unauthorized, got {response.status_code}"

    # Optionally, ensure the response body (if any) is empty or JSON with an error message
    # The OpenAPI spec does not define a response body for 401, so we only check that
    # the content is either empty or a JSON object.
    if response.content:
        try:
            json_body = response.json()
            assert isinstance(json_body, dict), "401 response body should be a JSON object if present"
        except ValueError:
            # If response is not JSON, that's acceptable as the spec does not require a body
            pass
