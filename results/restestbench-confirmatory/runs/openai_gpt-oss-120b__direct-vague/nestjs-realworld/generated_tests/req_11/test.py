import uuid
import requests

BASE_URL = "http://localhost:3000/api"


def _register_user(username: str, email: str, password: str) -> dict:
    """Register a new user and return the parsed JSON response."""
    resp = requests.post(
        f"{BASE_URL}/users",
        json={"user": {"username": username, "email": email, "password": password}},
    )
    assert resp.status_code == 201, f"Unexpected status {resp.status_code} on registration"
    data = resp.json()
    # Verify response structure
    assert isinstance(data, dict), "Response is not a JSON object"
    assert "user" in data, "Missing 'user' key in registration response"
    user = data["user"]
    for field in ("email", "username", "token", "bio", "image"):
        assert field in user, f"Missing '{field}' in registered user data"
        assert isinstance(user[field], str), f"'{field}' should be a string"
    return user


def _login_user(email: str, password: str) -> requests.Response:
    """Perform login request and return the raw response."""
    return requests.post(
        f"{BASE_URL}/users/login",
        json={"user": {"email": email, "password": password}},
    )


def test_user_login_password_verification():
    # ----- Arrange: create a unique test user -----
    unique_id = uuid.uuid4().hex[:8]
    username = f"testuser_{unique_id}"
    email = f"{username}@example.com"
    password = "StrongPass!123"

    registered_user = _register_user(username, email, password)

    # ----- Act: successful login -----
    success_resp = _login_user(email, password)

    # ----- Assert: successful login response -----
    assert success_resp.status_code in (200, 201), (
        f"Expected 200 or 201 on successful login, got {success_resp.status_code}"
    )
    success_json = success_resp.json()
    assert isinstance(success_json, dict), "Login response is not a JSON object"
    assert "user" in success_json, "Login response missing 'user' key"
    logged_user = success_json["user"]
    # Verify required fields exist and have correct types/values
    assert isinstance(logged_user.get("email"), str), "'email' should be a string"
    assert logged_user["email"] == email, "Logged in email does not match"
    assert isinstance(logged_user.get("username"), str), "'username' should be a string"
    assert logged_user["username"] == username, "Logged in username does not match"
    assert isinstance(logged_user.get("token"), str), "'token' should be a string"
    assert logged_user["token"], "Token should not be empty"
    # Password must never be echoed back
    assert "password" not in logged_user, "Password should not be present in login response"

    # ----- Act: login with wrong password -----
    wrong_resp = _login_user(email, "IncorrectPassword!999")

    # ----- Assert: failed login response -----
    assert wrong_resp.status_code == 401, (
        f"Expected 401 for wrong password, got {wrong_resp.status_code}"
    )
    # The body may be empty or contain an error object; ensure it's not a successful user payload
    if wrong_resp.content:
        error_json = wrong_resp.json()
        assert isinstance(error_json, dict), "Error response should be a JSON object"
        # The spec defines a GenericError model under 422, but 401 has no schema.
        # Ensure it does NOT contain a 'user' key.
        assert "user" not in error_json, "Error response should not contain 'user' key"
