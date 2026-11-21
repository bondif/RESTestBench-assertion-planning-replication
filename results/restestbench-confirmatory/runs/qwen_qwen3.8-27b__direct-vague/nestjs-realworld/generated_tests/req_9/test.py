import pytest
import requests
import uuid


BASE_URL = "http://localhost:3000/api"


def generate_unique_username():
    return f"testuser_{uuid.uuid4().hex[:8]}"


def generate_unique_email():
    return f"test_{uuid.uuid4().hex[:8]}@example.com"


def test_user_creation_rejects_duplicate_username():
    """
    Test that creating a user with a duplicate username is rejected.
    """
    unique_username = generate_unique_username()
    unique_email = generate_unique_email()
    password = "TestPassword123!"

    # First, create a user with the unique username
    create_user_payload = {
        "user": {
            "username": unique_username,
            "email": unique_email,
            "password": password
        }
    }

    response1 = requests.post(f"{BASE_URL}/users", json=create_user_payload)
    assert response1.status_code == 201, f"Expected 201 for first user creation, got {response1.status_code}: {response1.text}"

    # Verify the user was created successfully
    data1 = response1.json()
    assert "user" in data1, "Response should contain 'user' key"
    assert data1["user"]["username"] == unique_username
    assert data1["user"]["email"] == unique_email

    # Now, try to create another user with the same username but different email
    duplicate_username_payload = {
        "user": {
            "username": unique_username,
            "email": generate_unique_email(),
            "password": password
        }
    }

    response2 = requests.post(f"{BASE_URL}/users", json=duplicate_username_payload)
    assert response2.status_code == 422, f"Expected 422 for duplicate username, got {response2.status_code}: {response2.text}"

    # Verify the error response structure
    error_data = response2.json()
    assert "errors" in error_data, "Error response should contain 'errors' key"
    assert "body" in error_data["errors"], "Errors should contain 'body' key"
    assert isinstance(error_data["errors"]["body"], list), "Error body should be a list"
    assert len(error_data["errors"]["body"]) > 0, "Error body should contain at least one error message"


def test_user_creation_rejects_duplicate_email():
    """
    Test that creating a user with a duplicate email is rejected.
    """
    unique_username = generate_unique_username()
    unique_email = generate_unique_email()
    password = "TestPassword123!"

    # First, create a user with the unique email
    create_user_payload = {
        "user": {
            "username": unique_username,
            "email": unique_email,
            "password": password
        }
    }

    response1 = requests.post(f"{BASE_URL}/users", json=create_user_payload)
    assert response1.status_code == 201, f"Expected 201 for first user creation, got {response1.status_code}: {response1.text}"

    # Verify the user was created successfully
    data1 = response1.json()
    assert "user" in data1, "Response should contain 'user' key"
    assert data1["user"]["username"] == unique_username
    assert data1["user"]["email"] == unique_email

    # Now, try to create another user with the same email but different username
    duplicate_email_payload = {
        "user": {
            "username": generate_unique_username(),
            "email": unique_email,
            "password": password
        }
    }

    response2 = requests.post(f"{BASE_URL}/users", json=duplicate_email_payload)
    assert response2.status_code == 422, f"Expected 422 for duplicate email, got {response2.status_code}: {response2.text}"

    # Verify the error response structure
    error_data = response2.json()
    assert "errors" in error_data, "Error response should contain 'errors' key"
    assert "body" in error_data["errors"], "Errors should contain 'body' key"
    assert isinstance(error_data["errors"]["body"], list), "Error body should be a list"
    assert len(error_data["errors"]["body"]) > 0, "Error body should contain at least one error message"


def test_user_creation_rejects_duplicate_username_and_email():
    """
    Test that creating a user with both duplicate username and email is rejected.
    """
    unique_username = generate_unique_username()
    unique_email = generate_unique_email()
    password = "TestPassword123!"

    # First, create a user
    create_user_payload = {
        "user": {
            "username": unique_username,
            "email": unique_email,
            "password": password
        }
    }

    response1 = requests.post(f"{BASE_URL}/users", json=create_user_payload)
    assert response1.status_code == 201, f"Expected 201 for first user creation, got {response1.status_code}: {response1.text}"

    # Now, try to create another user with the same username AND email
    duplicate_both_payload = {
        "user": {
            "username": unique_username,
            "email": unique_email,
            "password": password
        }
    }

    response2 = requests.post(f"{BASE_URL}/users", json=duplicate_both_payload)
    assert response2.status_code == 422, f"Expected 422 for duplicate username and email, got {response2.status_code}: {response2.text}"

    # Verify the error response structure
    error_data = response2.json()
    assert "errors" in error_data, "Error response should contain 'errors' key"
    assert "body" in error_data["errors"], "Errors should contain 'body' key"
    assert isinstance(error_data["errors"]["body"], list), "Error body should be a list"
    assert len(error_data["errors"]["body"]) > 0, "Error body should contain at least one error message"
