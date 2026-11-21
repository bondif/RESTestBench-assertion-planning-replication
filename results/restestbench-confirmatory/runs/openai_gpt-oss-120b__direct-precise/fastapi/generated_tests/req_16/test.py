import pytest
import requests

BASE_URL = "http://localhost:8000"


@pytest.mark.parametrize(
    "email",
    ["jVgQr@example.com"],
)
def test_password_recovery_nonexistent_user(email: str):
    """
    Verify that attempting to recover a password for a user that does not exist
    returns a 404 Not Found response.
    """
    url = f"{BASE_URL}/api/v1/password-recovery/{email}"
    response = requests.post(url, timeout=5)

    # The API should indicate that the user does not exist.
    assert response.status_code == 404, f"Expected 404, got {response.status_code}"

    # If a JSON body is returned, it should contain a message field describing the error.
    try:
        data = response.json()
    except ValueError:
        pytest.fail("Response is not valid JSON")

    assert isinstance(data, dict), "Response JSON should be an object"
    assert "message" in data, "Response JSON should contain a 'message' key"
    assert isinstance(data["message"], str), "'message' should be a string"
    # The exact wording may vary; we only check that it mentions the email or not found.
    assert email in data["message"] or "not found" in data["message"].lower(), (
        "Error message should reference the missing email or indicate not found"
    )
