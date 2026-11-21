import pytest
import requests

BASE_URL = "http://localhost:8000"


def test_get_item_invalid_uuid():
    """
    The GET /api/v1/items/{id} endpoint must reject a non‑UUID path parameter
    such as 'not-a-uuid' and respond with HTTP 422 Validation Error.
    """
    url = f"{BASE_URL}/api/v1/items/not-a-uuid"
    response = requests.get(url)

    # Planned assertion: the request should be rejected with a 422 status code.
    assert response.status_code == 422
