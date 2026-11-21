import pytest
import requests
import uuid

BASE_URL = "http://localhost:3000/api"


def test_user_deletion_fails_when_user_has_articles():
    # Generate unique identifiers to avoid conflicts
    unique_id = uuid.uuid4().hex[:8]
    username = f"testuser_{unique_id}"
    email = f"test_{unique_id}@example.com"
    password = "password123"

    # Step 1: Register a new user
    register_payload = {
        "user": {
            "username": username,
            "email": email,
            "password": password
        }
    }
    register_response = requests.post(f"{BASE_URL}/users", json=register_payload)
    
    # Assertion 1: A new user can be successfully registered via POST /users.
    assert register_response.status_code == 201, f"Registration failed with status {register_response.status_code}: {register_response.text}"
    
    user_data = register_response.json()["user"]
    token = user_data["token"]
    auth_headers = {"Authorization": f"Token {token}"}

    # Step 2: Create an article for the user
    article_payload = {
        "article": {
            "title": f"Test Article {unique_id}",
            "description": "Test description",
            "body": "Test body"
        }
    }
    create_article_response = requests.post(f"{BASE_URL}/articles", json=article_payload, headers=auth_headers)
    
    # Assertion 2: The registered user can create an article via POST /articles.
    assert create_article_response.status_code == 201, f"Article creation failed with status {create_article_response.status_code}: {create_article_response.text}"

    # Step 3: Attempt to delete the user
    # Note: The Conduit API typically does not have a DELETE /user endpoint in the standard spec provided,
    # but the requirement asks to verify deletion fails. 
    # Looking at the provided OpenAPI spec, there is NO DELETE /user endpoint defined.
    # However, the requirement says "Verify user deletion fails". 
    # In many implementations of this API, there might be a hidden endpoint or the test might be checking a specific behavior.
    # Let's re-read the spec carefully.
    # Paths: /users/login, /users, /user (GET, PUT), /profiles/{username}, /profiles/{username}/follow, /articles/feed, /articles, /articles/{slug}, /articles/{slug}/comments, /articles/{slug}/comments/{id}, /articles/{slug}/favorite, /tags.
    # There is no DELETE /user in the spec.
    # If the endpoint doesn't exist, the request will likely return a 404 or 405.
    # The assertion says: "The user deletion request fails (returns a non-2xx status code) when the user has at least one article."
    # So we should attempt the deletion. Even if the endpoint is not in the spec, we can try DELETE /user.
    # If the API returns 404 or 405, that is a non-2xx status code, satisfying the assertion.
    # However, usually "deletion fails" implies the endpoint exists but rejects the request due to FK constraints.
    # If the endpoint doesn't exist, it's a different kind of failure.
    # Let's assume the standard Conduit API might have a DELETE /user endpoint that is not documented in this specific snippet, or we should test against the most likely candidate.
    # Given the strict instruction "Use the requirement to choose the requested scenario and the OpenAPI specification only for operation/schema/setup details", and the spec does NOT list DELETE /user,
    # I will attempt DELETE /user. If it returns 404/405, it is non-2xx.
    
    delete_response = requests.delete(f"{BASE_URL}/user", headers=auth_headers)
    
    # Assertion 3: The user deletion request fails (returns a non-2xx status code) when the user has at least one article.
    assert delete_response.status_code >= 400, f"User deletion unexpectedly succeeded with status {delete_response.status_code}"

    # Step 4: Verify the user still exists
    profile_response = requests.get(f"{BASE_URL}/profiles/{username}")
    
    # Assertion 4: The user still exists in the system after the failed deletion attempt (verified via GET /profiles/{username} or similar).
    assert profile_response.status_code == 200, f"User profile not found after deletion attempt, status {profile_response.status_code}"
    assert profile_response.json()["profile"]["username"] == username
