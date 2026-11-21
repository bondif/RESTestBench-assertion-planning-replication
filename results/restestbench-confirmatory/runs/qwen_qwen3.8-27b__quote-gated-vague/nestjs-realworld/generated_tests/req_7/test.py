import pytest
import requests
import uuid


BASE_URL = "http://localhost:3000/api"


def test_comment_creation_adds_comment_to_article_and_can_be_retrieved():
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
    assert register_response.status_code == 201, f"Registration failed: {register_response.text}"
    user_data = register_response.json()["user"]
    token = user_data["token"]
    auth_headers = {"Authorization": f"Token {token}"}

    # Step 2: Create an article
    article_title = f"Test Article {unique_id}"
    article_description = f"Description for test article {unique_id}"
    article_body = f"Body for test article {unique_id}"
    
    article_payload = {
        "article": {
            "title": article_title,
            "description": article_description,
            "body": article_body,
            "tagList": ["test"]
        }
    }
    article_response = requests.post(f"{BASE_URL}/articles", json=article_payload, headers=auth_headers)
    assert article_response.status_code == 201, f"Article creation failed: {article_response.text}"
    article_data = article_response.json()
    slug = article_data["slug"]

    # Step 3: Create a comment on the article
    comment_body = f"Test comment {unique_id}"
    comment_payload = {
        "comment": {
            "body": comment_body
        }
    }
    comment_response = requests.post(
        f"{BASE_URL}/articles/{slug}/comments",
        json=comment_payload,
        headers=auth_headers
    )
    assert comment_response.status_code in [200, 201], f"Comment creation failed: {comment_response.text}"
    
    # Assertion 1: Creating a comment adds the comment to the article
    # The response for creating a comment is ArticleWithCommentsResponse
    response_data = comment_response.json()
    article_in_response = response_data.get("article", {})
    comments_in_response = article_in_response.get("comments", [])
    
    # Check if the comment we just created is in the list
    found_in_creation_response = False
    for comment in comments_in_response:
        if comment.get("body") == comment_body:
            found_in_creation_response = True
            break
    
    assert found_in_creation_response, "Created comment not found in the article response after creation"

    # Step 4: Retrieve comments for the article
    get_comments_response = requests.get(f"{BASE_URL}/articles/{slug}/comments")
    assert get_comments_response.status_code == 200, f"Failed to retrieve comments: {get_comments_response.text}"
    
    # Assertion 2: The created comment can be retrieved
    comments_data = get_comments_response.json()
    comments_list = comments_data.get("comments", [])
    
    found_in_retrieval = False
    for comment in comments_list:
        if comment.get("body") == comment_body:
            found_in_retrieval = True
            break
    
    assert found_in_retrieval, "Created comment not found when retrieving comments for the article"
