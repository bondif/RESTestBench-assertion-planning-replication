import pytest
import requests
import time
import uuid

BASE_URL = "http://localhost:3000/api"


def generate_unique_string(prefix="test"):
    return f"{prefix}_{uuid.uuid4().hex[:8]}"


def register_user():
    """Register a new user and return the token."""
    username = generate_unique_string("user")
    email = f"{username}@test.com"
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
    assert response.status_code == 201, f"User registration failed: {response.text}"
    data = response.json()
    assert "user" in data
    assert "token" in data["user"]
    return data["user"]["token"]


def create_article(token, title=None, description=None, body=None):
    """Create a new article and return the article data."""
    if title is None:
        title = generate_unique_string("article")
    if description is None:
        description = "Test description"
    if body is None:
        body = "Test body content"
    
    response = requests.post(
        f"{BASE_URL}/articles",
        headers={"Authorization": f"Token {token}"},
        json={
            "article": {
                "title": title,
                "description": description,
                "body": body,
                "tagList": ["test"]
            }
        }
    )
    assert response.status_code == 201, f"Article creation failed: {response.text}"
    data = response.json()
    assert "slug" in data
    assert "created" in data
    assert "updated" in data
    return data


def get_article(token, slug):
    """Get an article by slug."""
    response = requests.get(
        f"{BASE_URL}/articles/{slug}",
        headers={"Authorization": f"Token {token}"}
    )
    assert response.status_code == 200, f"Failed to get article: {response.text}"
    data = response.json()
    assert "article" in data
    return data["article"]


def update_article(token, slug, title=None, description=None, body=None):
    """Update an article and return the updated article data."""
    update_data = {}
    if title is not None:
        update_data["title"] = title
    if description is not None:
        update_data["description"] = description
    if body is not None:
        update_data["body"] = body
    
    response = requests.put(
        f"{BASE_URL}/articles/{slug}",
        headers={"Authorization": f"Token {token}"},
        json={
            "article": update_data
        }
    )
    assert response.status_code == 200, f"Article update failed: {response.text}"
    data = response.json()
    assert "article" in data
    return data["article"]


def test_article_updated_timestamp_changes_on_update_but_created_remains_unchanged():
    """
    Verify that when an article is updated:
    1. The 'updated' timestamp changes
    2. The 'created' timestamp remains unchanged
    """
    # Step 1: Register a new user
    token = register_user()
    
    # Step 2: Create a new article
    original_article = create_article(
        token,
        title="Original Title",
        description="Original Description",
        body="Original Body"
    )
    
    original_slug = original_article["slug"]
    original_created = original_article["created"]
    original_updated = original_article["updated"]
    
    # Verify initial state
    assert original_created is not None
    assert original_updated is not None
    
    # Step 3: Wait a bit to ensure timestamps will be different
    time.sleep(1.1)
    
    # Step 4: Update the article
    updated_article = update_article(
        token,
        original_slug,
        title="Updated Title",
        description="Updated Description",
        body="Updated Body"
    )
    
    updated_created = updated_article["created"]
    updated_updated = updated_article["updated"]
    
    # Step 5: Verify that the created timestamp remains unchanged
    assert updated_created == original_created, \
        f"Created timestamp changed: original={original_created}, updated={updated_created}"
    
    # Step 6: Verify that the updated timestamp has changed
    assert updated_updated != original_updated, \
        f"Updated timestamp did not change: original={original_updated}, updated={updated_updated}"
    
    # Step 7: Verify that the updated timestamp is later than the original updated timestamp
    # Parse ISO format timestamps for comparison
    from datetime import datetime
    
    def parse_datetime(dt_str):
        # Handle different ISO format variations
        if dt_str.endswith('Z'):
            dt_str = dt_str[:-1] + '+00:00'
        return datetime.fromisoformat(dt_str)
    
    original_updated_dt = parse_datetime(original_updated)
    updated_updated_dt = parse_datetime(updated_updated)
    
    assert updated_updated_dt > original_updated_dt, \
        f"Updated timestamp is not later than original: original={original_updated}, updated={updated_updated}"
    
    # Step 8: Verify the article content was actually updated
    assert updated_article["title"] == "Updated Title"
    assert updated_article["description"] == "Updated Description"
    assert updated_article["body"] == "Updated Body"
    
    # Step 9: Verify the slug remains the same
    assert updated_article["slug"] == original_slug
