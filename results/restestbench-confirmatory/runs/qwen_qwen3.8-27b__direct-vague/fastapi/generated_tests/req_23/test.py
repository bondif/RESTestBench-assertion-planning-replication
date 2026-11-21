import pytest
import requests
import uuid


BASE_URL = "http://localhost:8000"
ADMIN_EMAIL = "admin@example.com"
ADMIN_PASSWORD = "password123"


def get_access_token(email: str, password: str) -> str:
    """Get an access token using the login endpoint."""
    url = f"{BASE_URL}/api/v1/login/access-token"
    data = {
        "grant_type": "password",
        "username": email,
        "password": password,
    }
    response = requests.post(url, data=data)
    assert response.status_code == 200, f"Login failed with status {response.status_code}: {response.text}"
    token_data = response.json()
    assert "access_token" in token_data, f"Access token not found in response: {token_data}"
    return token_data["access_token"]


def test_retrieve_registered_user_by_id():
    """
    Test that retrieving a registered user by ID works correctly.
    
    Steps:
    1. Log in as admin to get an access token.
    2. Create a new user using the admin token.
    3. Retrieve the created user by their ID.
    4. Verify the response status code, structure, and data.
    """
    # Step 1: Get admin access token
    admin_token = get_access_token(ADMIN_EMAIL, ADMIN_PASSWORD)
    headers = {"Authorization": f"Bearer {admin_token}"}

    # Step 2: Create a new user
    create_url = f"{BASE_URL}/api/v1/users/"
    user_data = {
        "email": f"test_user_{uuid.uuid4().hex[:8]}@example.com",
        "password": "securepass123",
        "full_name": "Test User",
        "is_active": True,
        "is_superuser": False,
    }
    create_response = requests.post(create_url, json=user_data, headers=headers)
    assert create_response.status_code == 200, f"User creation failed with status {create_response.status_code}: {create_response.text}"
    
    created_user = create_response.json()
    assert "id" in created_user, f"Created user response missing 'id': {created_user}"
    assert "email" in created_user, f"Created user response missing 'email': {created_user}"
    assert created_user["email"] == user_data["email"], f"Email mismatch: expected {user_data['email']}, got {created_user['email']}"
    assert created_user["full_name"] == user_data["full_name"], f"Full name mismatch: expected {user_data['full_name']}, got {created_user['full_name']}"
    
    user_id = created_user["id"]
    assert isinstance(user_id, str), f"User ID should be a string, got {type(user_id)}"
    
    # Validate that the ID is a valid UUID
    try:
        uuid.UUID(user_id)
    except ValueError:
        pytest.fail(f"User ID is not a valid UUID: {user_id}")

    # Step 3: Retrieve the user by ID
    retrieve_url = f"{BASE_URL}/api/v1/users/{user_id}"
    retrieve_response = requests.get(retrieve_url, headers=headers)
    
    # Step 4: Verify the response
    assert retrieve_response.status_code == 200, f"Retrieve user by ID failed with status {retrieve_response.status_code}: {retrieve_response.text}"
    
    retrieved_user = retrieve_response.json()
    
    # Check required fields in UserPublic schema
    assert "id" in retrieved_user, f"Retrieved user missing 'id': {retrieved_user}"
    assert "email" in retrieved_user, f"Retrieved user missing 'email': {retrieved_user}"
    
    # Verify the data matches the created user
    assert retrieved_user["id"] == user_id, f"ID mismatch: expected {user_id}, got {retrieved_user['id']}"
    assert retrieved_user["email"] == user_data["email"], f"Email mismatch: expected {user_data['email']}, got {retrieved_user['email']}"
    assert retrieved_user["full_name"] == user_data["full_name"], f"Full name mismatch: expected {user_data['full_name']}, got {retrieved_user['full_name']}"
    assert retrieved_user["is_active"] == user_data["is_active"], f"is_active mismatch: expected {user_data['is_active']}, got {retrieved_user['is_active']}"
    assert retrieved_user["is_superuser"] == user_data["is_superuser"], f"is_superuser mismatch: expected {user_data['is_superuser']}, got {retrieved_user['is_superuser']}"
    
    # Verify data types
    assert isinstance(retrieved_user["id"], str), f"ID should be a string, got {type(retrieved_user['id'])}"
    assert isinstance(retrieved_user["email"], str), f"Email should be a string, got {type(retrieved_user['email'])}"
    assert isinstance(retrieved_user["is_active"], bool), f"is_active should be a boolean, got {type(retrieved_user['is_active'])}"
    assert isinstance(retrieved_user["is_superuser"], bool), f"is_superuser should be a boolean, got {type(retrieved_user['is_superuser'])}"
    
    # Verify email format
    assert "@" in retrieved_user["email"], f"Email should contain '@': {retrieved_user['email']}"
