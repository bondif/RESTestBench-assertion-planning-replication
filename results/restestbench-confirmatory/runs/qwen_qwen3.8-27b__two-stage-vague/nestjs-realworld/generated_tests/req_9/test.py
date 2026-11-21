import requests
import uuid


def test_user_creation_rejects_duplicate_username_or_email():
    base_url = "http://localhost:3000/api"
    unique_suffix = uuid.uuid4().hex[:8]
    username = f"testuser_{unique_suffix}"
    email = f"test_{unique_suffix}@example.com"
    password = "password123"

    # Create the initial user
    create_payload = {
        "user": {
            "username": username,
            "email": email,
            "password": password
        }
    }
    resp = requests.post(f"{base_url}/users", json=create_payload)
    assert resp.status_code == 201, f"Initial user creation failed with status {resp.status_code}: {resp.text}"

    # Test duplicate username
    duplicate_username_payload = {
        "user": {
            "username": username,
            "email": f"other_{unique_suffix}@example.com",
            "password": password
        }
    }
    resp_dup_username = requests.post(f"{base_url}/users", json=duplicate_username_payload)
    assert resp_dup_username.status_code == 422, f"Expected 422 for duplicate username, got {resp_dup_username.status_code}"
    body_dup_username = resp_dup_username.json()
    assert "errors" in body_dup_username, f"Response body for duplicate username missing 'errors' object: {body_dup_username}"

    # Test duplicate email
    duplicate_email_payload = {
        "user": {
            "username": f"otheruser_{unique_suffix}",
            "email": email,
            "password": password
        }
    }
    resp_dup_email = requests.post(f"{base_url}/users", json=duplicate_email_payload)
    assert resp_dup_email.status_code == 422, f"Expected 422 for duplicate email, got {resp_dup_email.status_code}"
    body_dup_email = resp_dup_email.json()
    assert "errors" in body_dup_email, f"Response body for duplicate email missing 'errors' object: {body_dup_email}"
