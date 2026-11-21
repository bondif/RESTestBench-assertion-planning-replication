import pytest
import requests
import uuid
import time

BASE_URL = "http://localhost:3000/api"


def generate_unique_username():
    return f"testuser_{uuid.uuid4().hex[:8]}"


def generate_unique_email():
    return f"test_{uuid.uuid4().hex[:8]}@example.com"


def register_user(username, email, password="Test123!"):
    """Register a new user and return the token."""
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
    assert response.status_code == 201, f"User registration failed: {response.text}"
    data = response.json()
    assert "user" in data
    assert "token" in data["user"]
    return data["user"]["token"]


def create_article(token, title, description, body, tag_list=None):
    """Create an article and return the article data."""
    if tag_list is None:
        tag_list = []
    
    response = requests.post(
        f"{BASE_URL}/articles",
        headers={"Authorization": f"Token {token}"},
        json={
            "article": {
                "title": title,
                "description": description,
                "body": body,
                "tagList": tag_list
            }
        }
    )
    assert response.status_code == 201, f"Article creation failed: {response.text}"
    return response.json()


def test_article_slugs_are_unique_with_random_suffix():
    """
    Verify that article slugs are unique and contain a random suffix.
    
    The requirement states that article slugs should be unique with a random suffix.
    This test:
    1. Creates multiple articles with the same title
    2. Verifies that each article gets a unique slug
    3. Verifies that the slugs contain a random suffix (different from the base title slug)
    """
    # Generate unique user credentials
    username = generate_unique_username()
    email = generate_unique_email()
    
    # Register a new user
    token = register_user(username, email)
    
    # Define a common title that would normally produce the same slug
    common_title = "Test Article for Slug Uniqueness"
    common_description = "This is a test description"
    common_body = "This is the body of the test article"
    
    # Create multiple articles with the same title
    num_articles = 5
    slugs = []
    
    for i in range(num_articles):
        article_data = create_article(
            token,
            title=common_title,
            description=common_description,
            body=common_body,
            tag_list=["test", "slug"]
        )
        
        # Verify article was created successfully
        assert "slug" in article_data, f"Article response missing slug: {article_data}"
        slug = article_data["slug"]
        slugs.append(slug)
        
        # Verify the slug is a non-empty string
        assert isinstance(slug, str), f"Slug should be a string, got {type(slug)}"
        assert len(slug) > 0, "Slug should not be empty"
        
        # Verify the slug contains the base title (or a portion of it)
        # The base slug would typically be derived from the title
        base_slug_part = common_title.lower().replace(" ", "-")
        # Check that the slug contains some part of the title
        assert base_slug_part[:10] in slug or slug.startswith(base_slug_part[:10]), \
            f"Slug '{slug}' should contain part of the title '{common_title}'"
    
    # Verify all slugs are unique
    assert len(slugs) == len(set(slugs)), \
        f"Slugs should be unique, but got duplicates: {slugs}"
    
    # Verify that slugs have a random suffix (they should differ from each other)
    # Since all titles are the same, the only way slugs can be unique is via a random suffix
    # Check that not all slugs are identical (which would mean no random suffix)
    assert len(set(slugs)) > 1, \
        f"All slugs are identical, suggesting no random suffix is added: {slugs}"
    
    # Verify that the slugs are different from each other
    for i in range(len(slugs)):
        for j in range(i + 1, len(slugs)):
            assert slugs[i] != slugs[j], \
                f"Slugs at index {i} and {j} should be different: {slugs[i]} vs {slugs[j]}"
    
    # Verify that each slug can be used to retrieve the correct article
    for i, slug in enumerate(slugs):
        response = requests.get(f"{BASE_URL}/articles/{slug}")
        assert response.status_code == 200, \
            f"Failed to retrieve article with slug '{slug}': {response.text}"
        
        article = response.json()["article"]
        assert article["slug"] == slug, \
            f"Retrieved article slug '{article['slug']}' does not match requested slug '{slug}'"
        assert article["title"] == common_title, \
            f"Retrieved article title '{article['title']}' does not match expected title '{common_title}'"
