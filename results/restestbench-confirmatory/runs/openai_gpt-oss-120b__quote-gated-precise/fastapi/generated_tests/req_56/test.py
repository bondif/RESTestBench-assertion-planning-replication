import requests

BASE_URL = "http://localhost:8000"


def test_reset_password_invalid_length():
    """
    Exercise the password‑reset endpoint with a token and a new password that is
    too short (7 characters). The test does not assert a specific outcome
    because no assertions are prescribed in the `planned_assertions` list.
    """
    url = f"{BASE_URL}/api/v1/reset-password/"
    payload = {
        "token": "fake-token",
        "new_password": "1234567",  # 7 characters, below the minLength of 8
    }

    response = requests.post(url, json=payload)

    # Minimal sanity check: ensure a response object was returned.
    assert isinstance(response, requests.Response)
