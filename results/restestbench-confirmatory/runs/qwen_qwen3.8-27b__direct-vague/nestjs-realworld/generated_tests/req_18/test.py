import pytest
import requests
import uuid
import time

BASE_URL = "http://localhost:3000/api"


def generate_unique_username():
    return f"testuser_{uuid.uuid4().hex[:8]}"


def generate_unique_email():
    return f"test_{uuid.uuid4().hex[:8]}@example.com"


def test_article_taglist_stored_and_persisted_as_simple_array():
    """
    Verify that article tagList is correctly stored and persisted as a simple-array.
    
    Steps:
    1. Register a new user
    2. Create an article with a specific tagList
    3. Verify the tagList in the creation response is a list of strings
    4. Retrieve the article and verify the tagList is persisted correctly
    5. Verify the tagList is a simple array (list of strings, not objects)
    """
    # Step 1: Register a new user
    username = generate_unique_username()
    email = generate_unique_email()
    password = "TestPassword123!"
    
    register_payload = {
        "user": {
            "username": username,
            "email": email,
            "password": password
        }
    }
    
    register_response = requests.post(f"{BASE_URL}/users", json=register_payload)
    assert register_response.status_code == 201, f"Registration failed: {register_response.text}"
    
    user_data = register_response.json()
    assert "user" in user_data, "Response should contain 'user' key"
    token = user_data["user"]["token"]
    assert token, "Token should not be empty"
    
    # Step 2: Create an article with specific tags
    test_tags = ["python", "testing", "pytest"]
    article_title = f"Test Article {uuid.uuid4().hex[:8]}"
    article_description = "This is a test article for tagList verification"
    article_body = "This is the body of the test article."
    
    create_article_payload = {
        "article": {
            "title": article_title,
            "description": article_description,
            "body": article_body,
            "tagList": test_tags
        }
    }
    
    headers = {
        "Authorization": f"Token {token}",
        "Content-Type": "application/json"
    }
    
    create_response = requests.post(f"{BASE_URL}/articles", json=create_article_payload, headers=headers)
    assert create_response.status_code == 201, f"Article creation failed: {create_response.text}"
    
    # Step 3: Verify tagList in creation response
    article_data = create_response.json()
    assert "tagList" in article_data, "Created article should have tagList"
    tag_list_from_create = article_data["tagList"]
    
    # Verify tagList is a list
    assert isinstance(tag_list_from_create, list), f"tagList should be a list, got {type(tag_list_from_create)}"
    
    # Verify tagList contains the expected tags
    assert tag_list_from_create == test_tags, f"tagList should match {test_tags}, got {tag_list_from_create}"
    
    # Verify each element is a string (simple array)
    for tag in tag_list_from_create:
        assert isinstance(tag, str), f"Each tag should be a string, got {type(tag)}"
    
    # Get the slug for retrieval
    slug = article_data["slug"]
    assert slug, "Article should have a slug"
    
    # Step 4: Retrieve the article and verify tagList is persisted
    get_response = requests.get(f"{BASE_URL}/articles/{slug}")
    assert get_response.status_code == 200, f"Article retrieval failed: {get_response.text}"
    
    article_response = get_response.json()
    assert "article" in article_response, "Response should contain 'article' key"
    retrieved_article = article_response["article"]
    
    assert "tagList" in retrieved_article, "Retrieved article should have tagList"
    tag_list_from_get = retrieved_article["tagList"]
    
    # Verify tagList is a list
    assert isinstance(tag_list_from_get, list), f"tagList should be a list, got {type(tag_list_from_get)}"
    
    # Verify tagList contains the expected tags (persisted correctly)
    assert tag_list_from_get == test_tags, f"Persisted tagList should match {test_tags}, got {tag_list_from_get}"
    
    # Verify each element is a string (simple array)
    for tag in tag_list_from_get:
        assert isinstance(tag, str), f"Each tag should be a string, got {type(tag)}"
    
    # Step 5: Verify it's a simple array - not nested objects or complex structures
    # Check that the tagList is exactly a flat list of strings
    assert len(tag_list_from_get) == len(test_tags), "tagList length should match"
    for i, tag in enumerate(tag_list_from_get):
        assert tag == test_tags[i], f"Tag at index {i} should be '{test_tags[i]}', got '{tag}'"
        assert not isinstance(tag, dict), "Tags should not be objects"
        assert not isinstance(tag, list), "Tags should not be nested arrays"
    
    # Cleanup: Delete the article
    delete_response = requests.delete(f"{BASE_URL}/articles/{slug}", headers=headers)
    assert delete_response.status_code == 200, f"Article deletion failed: {delete_response.text}"
