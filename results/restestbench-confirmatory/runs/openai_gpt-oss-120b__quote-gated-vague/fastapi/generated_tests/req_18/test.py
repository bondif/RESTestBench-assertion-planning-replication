import pytest
import requests

BASE_URL = "http://localhost:8000"


@pytest.mark.parametrize(
    "invalid_token,new_password",
    [
        ("invalid-token", "NewPass123"),  # token that does not exist / is malformed
    ],
)
def test_reset_password_invalid_token(invalid_token: str, new_password: str):
    """
    Requirement: Reset a password with an invalid reset token and confirm the reset is rejected.
    """
    # Prepare the payload according to the NewPassword schema
    payload = {
        "token": invalid_token,
        "new_password": new_password,
    }

    # Attempt the password reset
    response = requests.post(f"{BASE_URL}/api/v1/reset-password/", json=payload)

    # The operation should be attempted (request sent) – this is implicit by reaching this line.
    # The password reset should be rejected – i.e., the API must not return a successful 200 response.
    assert response.status_code != 200, (
        f"Expected the reset to be rejected, but got status {response.status_code} with body {response.text}"
    )
