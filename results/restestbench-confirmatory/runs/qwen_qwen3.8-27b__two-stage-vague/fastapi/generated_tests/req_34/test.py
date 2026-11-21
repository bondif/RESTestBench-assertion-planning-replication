import uuid
import requests
import pytest

BASE_URL = "http://localhost:8000"


def test_register_new_user():
    # Generate a unique email to avoid conflicts
    unique_id = str(uuid.uuid4())
    email = f"test_{unique_id}@example.com"
    password = "testpass123"
    full_name = "Test User"

    # Step 1: Register a new user
    signup_url = f"{BASE_URL}/api/v1/users/signup"
    signup_payload = {
        "email": email,
        "password": password,
        "full_name": full_name
    }
    signup_response = requests.post(signup_url, json=signup_payload)

    # Assertion 1: POST /api/v1/users/signup with a valid email and password returns a 200 status code.
    assert signup_response.status_code == 200, f"Expected 200, got {signup_response.status_code}: {signup_response.text}"

    # Assertion 2: The response body from POST /api/v1/users/signup contains a 'UserPublic' object with the provided email.
    user_data = signup_response.json()
    assert "email" in user_data, "Response body missing 'email' field"
    assert user_data["email"] == email, f"Expected email '{email}', got '{user_data['email']}'"

    # Assertion 3: The response body from POST /api/v1/users/signup contains a unique 'id' for the new user.
    assert "id" in user_data, "Response body missing 'id' field"
    user_id = user_data["id"]
    # Verify it's a valid UUID string
    try:
        uuid.UUID(user_id)
    except ValueError:
        pytest.fail(f"User id '{user_id}' is not a valid UUID")

    # Step 2: Retrieve the new user via GET /api/v1/users/{user_id}
    # First, we need an access token to authenticate this request.
    # We can use the newly registered user's credentials to get a token.
    login_url = f"{BASE_URL}/api/v1/login/access-token"
    login_data = {
        "username": email,
        "password": password
    }
    login_response = requests.post(login_url, data=login_data)

    # Assertion 5: The new user can be authenticated via POST /api/v1/login/access-token using the registered email and password.
    assert login_response.status_code == 200, f"Expected 200 for login, got {login_response.status_code}: {login_response.text}"
    token_data = login_response.json()
    assert "access_token" in token_data, "Login response missing 'access_token'"
    access_token = token_data["access_token"]

    # Now use the token to get the user by ID
    get_user_url = f"{BASE_URL}/api/v1/users/{user_id}"
    headers = {
        "Authorization": f"Bearer {access_token}"
    }
    get_user_response = requests.get(get_user_url, headers=headers)

    # Assertion 4: The new user can be retrieved via GET /api/v1/users/{user_id} using the id from the registration response.
    assert get_user_response.status_code == 200, f"Expected 200 for GET user, got {get_user_response.status_code}: {get_user_response.text}"
    retrieved_user = get_user_response.json()
    assert retrieved_user["id"] == user_id, f"Retrieved user id '{retrieved_user['id']}' does not match registered id '{user_id}'"
    assert retrieved_user["email"] == email, f"Retrieved user email '{retrieved_user['email']}' does not match registered email '{email}'"
