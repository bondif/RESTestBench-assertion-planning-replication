import uuid
import random
import string

import pytest
import requests


def _random_string(length: int = 12) -> str:
    """Generate a random alphanumeric string."""
    chars = string.ascii_letters + string.digits
    return "".join(random.choice(chars) for _ in range(length))


@pytest.mark.parametrize("email", ["admin@example.com"])
def test_register_existing_superuser_email(email: str) -> None:
    """
    Attempt to register a user with an email that already exists (the superuser).
    The API must reject the request with a 400 status and a specific error detail.
    """
    base_url = "http://localhost:8000"
    endpoint = "/api/v1/users/signup"
    url = f"{base_url}{endpoint}"

    payload = {
        "email": email,
        "password": _random_string(16),  # meets min length 8, max 40
        "full_name": f"Test User {_random_string(8)}",
    }

    response = requests.post(url, json=payload, timeout=10)

    # Verify HTTP status code
    assert response.status_code == 400, f"Expected status 400, got {response.status_code}"

    # Verify response is JSON
    try:
        data = response.json()
    except ValueError as exc:
        pytest.fail(f"Response is not valid JSON: {exc}")

    # Verify expected structure and content
    assert isinstance(data, dict), "Response JSON should be an object"
    assert "detail" in data, "Response JSON must contain a 'detail' field"
    assert isinstance(data["detail"], str), "'detail' field must be a string"
    expected_detail = "The user with this email already exists in the system"
    assert data["detail"] == expected_detail, (
        f"Expected detail message '{expected_detail}', got '{data['detail']}'"
    )
