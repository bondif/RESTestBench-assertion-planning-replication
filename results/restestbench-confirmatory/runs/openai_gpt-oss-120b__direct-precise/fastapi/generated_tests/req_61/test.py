import pytest
import requests

BASE_URL = "http://localhost:8000"


def test_signup_email_null_returns_422():
    """
    Attempt to register a new user with a null email.
    Expect a 422 Validation Error response.
    """
    url = f"{BASE_URL}/api/v1/users/signup"
    payload = {
        "email": None,                # intentionally null
        "password": "validpass123",   # meets password constraints
        "full_name": "Test User"
    }

    response = requests.post(url, json=payload)

    # ---- Status code ----
    assert response.status_code == 422, f"Expected status 422, got {response.status_code}"

    # ---- Response body structure ----
    try:
        data = response.json()
    except ValueError as exc:
        pytest.fail(f"Response is not valid JSON: {exc}")

    assert isinstance(data, dict), "Response JSON should be an object"
    assert "detail" in data, "Response JSON must contain 'detail' key"
    assert isinstance(data["detail"], list), "'detail' must be a list"

    # ---- Validation error content ----
    email_errors = [
        err for err in data["detail"]
        if isinstance(err, dict) and "loc" in err and any(part == "email" for part in err["loc"])
    ]

    assert email_errors, "Expected at least one validation error related to 'email' field"

    for err in email_errors:
        # each error should have the required keys
        for key in ("loc", "msg", "type"):
            assert key in err, f"Validation error missing '{key}' key"
        # loc should be a list with at least two elements (e.g., ['body', 'email'])
        assert isinstance(err["loc"], list) and len(err["loc"]) >= 2, "'loc' should be a list with field path"
        # msg should be a non‑empty string
        assert isinstance(err["msg"], str) and err["msg"], "'msg' should be a non‑empty string"
        # type should be a non‑empty string
        assert isinstance(err["type"], str) and err["type"], "'type' should be a non‑empty string"
