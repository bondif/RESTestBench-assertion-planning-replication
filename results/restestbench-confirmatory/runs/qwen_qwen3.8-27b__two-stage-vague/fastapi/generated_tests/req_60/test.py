import pytest
import requests


def test_get_item_by_invalid_uuid_returns_422():
    """
    Test that getting an item by an invalid UUID format returns a 422 status code
    and the response body contains a 'detail' field.
    """
    base_url = "http://localhost:8000"
    invalid_uuid = "not-a-uuid"
    url = f"{base_url}/api/v1/items/{invalid_uuid}"

    response = requests.get(url)

    # Assert the status code is 422
    assert response.status_code == 422, f"Expected status code 422, but got {response.status_code}"

    # Assert the response body contains a 'detail' field
    try:
        response_json = response.json()
    except ValueError:
        pytest.fail("Response body is not valid JSON")

    assert "detail" in response_json, "Response body does not contain a 'detail' field"
