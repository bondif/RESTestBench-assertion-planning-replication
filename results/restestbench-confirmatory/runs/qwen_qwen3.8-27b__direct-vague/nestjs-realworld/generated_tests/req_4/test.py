```python
import pytest
import requests
import uuid
import time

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
    return data["user"]["token"], username


def create_article(token, title, description, body, tag_list=None):
    """Create a new article and return the article data."""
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


def update_article(token, slug, title=None, description=None, body=None):
    """Update an article and return the response."""
    article_data = {}
    if title is not None:
        article_data["title"] = title
    if description is not None:
        article_data["description"] = description
    if body is not None:
        article_data["body"] = body
    
    response = requests.put(
        f"{BASE_URL}/articles/{slug}",
        headers={"Authorization": f"Token {token}"},
        json={
            "article": article_data
        }
    )
    return response


def get_article(slug):
    """Get an article by slug."""
    response = requests.get(f"{BASE_URL}/articles/{slug}")
    assert response.status_code == 200, f"Failed to get article: {response.text}"
    return response.json()


def test_article_update_changes_fields_and_preserves_slug():
    """
    Verify that updating an article changes the specified fields (title, description, body)
    and preserves the original slug.
    """
    # Step 1: Register a new user
    token, username = register_user()
    
    # Step 2: Create an article with initial values
    original_title = "Original Title"
    original_description = "Original Description"
    original_body = "Original Body Content"
    
    article = create_article(
        token,
        title=original_title,
        description=original_description,
        body=original_body,
        tag_list=["test", "update"]
    )
    
    # Verify article was created successfully
    assert "slug" in article, "Created article should have a slug"
    original_slug = article["slug"]
    assert original_slug, "Slug should not be empty"
    
    # Verify initial values
    assert article["title"] == original_title
    assert article["description"] == original_description
    assert article["body"] == original_body
    
    # Step 3: Update the article with new values
    new_title = "Updated Title"
    new_description = "Updated Description"
    new_body = "Updated Body Content"
    
    update_response = update_article(
        token,
        slug=original_slug,
        title=new_title,
        description=new_description,
        body=new_body
    )
    
    # Verify update was successful
    assert update_response.status_code == 200, f"Article update failed: {update_response.text}"
    
    updated_article_data = update_response.json()
    assert "article" in updated_article_data, "Response should contain 'article' key"
    updated_article = updated_article_data["article"]
    
    # Step 4: Verify that the fields were updated
    assert updated_article["title"] == new_title, f"Title should be updated to '{new_title}', but got '{updated_article['title']}'"
    assert updated_article["description"] == new_description, f"Description should be updated to '{new_description}', but got '{updated_article['description']}'"
    assert updated_article["body"] == new_body, f"Body should be updated to '{new_body}', but got '{updated_article['body']}'"
    
    # Step 5: Verify that the slug was preserved
    assert updated_article["slug"] == original_slug, f"Slug should be preserved as '{original_slug}', but got '{updated_article['slug']}'"
    
    # Step 6: Verify by fetching the article again to ensure persistence
    fetched_article_data = get_article(original_slug)
    fetched_article = fetched_article_data["article"]
    
    assert fetched_article["slug"] == original_slug, "Fetched article slug should match original"
    assert fetched_article["title"] == new_title, "Fetched article title should be the updated title"
    assert fetched_article["description"] == new_description, "Fetched article description should be the updated description"
    assert fetched_article["body"] == new_body, "Fetched article body should be the updated body"
    
    # Step 7: Verify that the article is still accessible via the original slug
    # (This is implicitly tested by the successful GET above)
    
    # Step 8: Test partial update - only update title, verify other fields remain unchanged
    partial_new_title = "Partially Updated Title"
    
    partial_update_response = update_article(
        token,
        slug=original_slug,
        title=partial_new_title
    )
    
    assert partial_update_response.status_code == 200, f"Partial article update failed: {partial_update_response.text}"
    
    partial_updated_article = partial_update_response.json()["article"]
    
    # Title should be updated
    assert partial_updated_article["title"] == partial_new_title, "Title should be updated in partial update"
    
    # Other fields should remain unchanged from the previous update
    assert partial_updated_article["description"] == new_description, "Description should remain unchanged in partial update"
    assert partial_updated_article["body"] == new_body, "Body should remain unchanged in partial update"
    
    # Slug should still be preserved
    assert partial_updated_article["slug"] == original_slug, "Slug should be preserved in partial update"
    
    #
