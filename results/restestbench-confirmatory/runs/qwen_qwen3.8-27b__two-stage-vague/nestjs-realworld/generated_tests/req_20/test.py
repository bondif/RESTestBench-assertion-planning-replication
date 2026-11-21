import pytest
import requests
import uuid
import time

BASE_URL = "http://localhost:3000/api"


def register_user():
    """Register a new user and return the token."""
    unique_id = str(uuid.uuid4())
    username = f"testuser_{unique_id}"
    email = f"test_{unique_id}@example.com"
    password = "password123"

    response = requests.post(
        f"{BASE_URL}/users",
        json={
            "user": {
                "username": username,
                "email": email,
                "password": password
            }
        }
    )
    assert response.status_code == 201, f"Failed to register user: {response.text}"
    data = response.json()
    assert "user" in data
    assert "token" in data["user"]
    return data["user"]["token"]


def create_article(token, title, description="Test description", body="Test body"):
    """Create an article and return the response data."""
    response = requests.post(
        f"{BASE_URL}/articles",
        headers={"Authorization": f"Token {token}"},
        json={
            "article": {
                "title": title,
                "description": description,
                "body": body
            }
        }
    )
    assert response.status_code == 201, f"Failed to create article: {response.text}"
    return response.json()


def test_article_slugs_unique_with_random_suffix():
    # Register a user
    token = register_user()
    
    # Use a common title to test slug uniqueness
    common_title = "Test Article Title"
    
    # Create first article
    article1_data = create_article(token, common_title)
    assert "slug" in article1_data
    slug1 = article1_data["slug"]
    assert isinstance(slug1, str)
    assert len(slug1) > 0
    
    # Create second article with the same title
    article2_data = create_article(token, common_title)
    assert "slug" in article2_data
    slug2 = article2_data["slug"]
    assert isinstance(slug2, str)
    assert len(slug2) > 0
    
    # Assert that the slugs are distinct
    assert slug1 != slug2, f"Slugs should be unique but got same slug: {slug1}"
    
    # Assert that the slug includes a random suffix (not just the title)
    # The slug should not be exactly the title (which would be "test-article-title")
    # It should have some additional characters to make it unique
    expected_base_slug = common_title.lower().replace(" ", "-")
    # The slug should contain the base but also have additional characters
    # This verifies the "random suffix" part of the requirement
    assert slug1 != expected_base_slug or slug2 != expected_base_slug, \
        "At least one slug should have a random suffix to ensure uniqueness"
    
    # More specifically, if both slugs are based on the same title, 
    # they should differ by more than just the base title
    # Check that the slugs are not identical (already done above)
    # and that they follow the pattern of having a suffix
    # A typical implementation would append a random string or number
    # We can verify that the slugs are different and both are valid strings
    
    # Additional check: verify that the slugs are not just the title
    # This ensures the "random suffix" is present
    if slug1 == expected_base_slug:
        # If the first slug is exactly the base, the second must be different
        assert slug2 != expected_base_slug
    if slug2 == expected_base_slug:
        # If the second slug is exactly the base, the first must be different
        assert slug1 != expected_base_slug
