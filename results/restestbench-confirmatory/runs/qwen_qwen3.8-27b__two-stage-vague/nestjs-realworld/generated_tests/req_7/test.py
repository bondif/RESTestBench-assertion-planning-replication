import pytest
import requests
import uuid

BASE_URL = "http://localhost:3000/api"


def test_comment_creation_and_retrieval():
    # Generate unique identifiers to avoid conflicts
    unique_id = uuid.uuid4().hex[:8]
    username = f"testuser_{unique_id}"
    email = f"test_{unique_id}@example.com"
    password = "password123"

    # 1. Register a new user
    register_payload = {
        "user": {
            "username": username,
            "email": email,
            "password": password
        }
    }
    register_resp = requests.post(f"{BASE_URL}/users", json=register_payload)
    assert register_resp.status_code == 201, f"Registration failed: {register_resp.text}"
    
    user_data = register_resp.json()["user"]
    token = user_data["token"]
    auth_headers = {"Authorization": f"Token {token}"}

    # 2. Create an article
    article_title = f"Test Article {unique_id}"
    article_description = f"Description for {unique_id}"
    article_body = f"Body for {unique_id}"
    
    article_payload = {
        "article": {
            "title": article_title,
            "description": article_description,
            "body": article_body
        }
    }
    article_resp = requests.post(f"{BASE_URL}/articles", json=article_payload, headers=auth_headers)
    assert article_resp.status_code == 201, f"Article creation failed: {article_resp.text}"
    
    article_data = article_resp.json()
    slug = article_data["slug"]

    # 3. Create a comment on the article
    comment_body = f"Test comment {unique_id}"
    comment_payload = {
        "comment": {
            "body": comment_body
        }
    }
    comment_resp = requests.post(
        f"{BASE_URL}/articles/{slug}/comments",
        json=comment_payload,
        headers=auth_headers
    )
    assert comment_resp.status_code in [200, 201], f"Comment creation failed: {comment_resp.text}"
    
    # 4. Verify the response from creating a comment includes the newly created comment
    comment_response_data = comment_resp.json()
    # The response schema is ArticleWithCommentsResponse, which has an 'article' object containing 'comments'
    # However, some implementations might return the comment directly or wrapped differently.
    # Based on the OpenAPI spec: "ArticleWithCommentsResponse" has an "article" property.
    # Let's check the structure.
    
    # The spec says:
    # "ArticleWithCommentsResponse": {
    #   "article": {
    #     ...
    #     "comments": [ ... ]
    #   }
    # }
    
    # But wait, looking at the response definition for POST /articles/{slug}/comments:
    # It references ArticleWithCommentsResponse.
    # Let's inspect the actual response structure to be safe, but we must assert based on the plan.
    # Plan: "The response from creating a comment includes the newly created comment in the article's comments list."
    
    # If the response is wrapped in 'article', we look there.
    # If it's not wrapped, we might need to handle it. 
    # Standard Conduit API usually returns { "comment": { ... } } for single comment creation?
    # Let's re-read the OpenAPI spec carefully.
    # Response 201/200 for CreateArticleComment -> $ref: ArticleWithCommentsResponse
    # ArticleWithCommentsResponse schema:
    # {
    #   "article": {
    #     "id": ...,
    #     "slug": ...,
    #     ...
    #     "comments": [
    #       {
    #         "id": ...,
    #         "body": ...
    #       }
    #     ]
    #   }
    # }
    
    # So the response should have an 'article' key.
    if "article" in comment_response_data:
        article_in_response = comment_response_data["article"]
        comments_in_response = article_in_response.get("comments", [])
    else:
        # Fallback if the implementation differs slightly from the strict spec structure
        # but let's stick to the spec first. If 'article' is not there, the test might fail.
        # However, some Conduit implementations return { "comment": { ... } } for POST comment.
        # Let's check the spec again.
        # "CreateArticleComment" -> "ArticleWithCommentsResponse"
        # This is unusual. Usually it's SingleCommentResponse.
        # But I must follow the provided OpenAPI spec.
        # If the spec says ArticleWithCommentsResponse, I will assume the structure is { "article": { ... "comments": [...] } }
        
        # If the structure is different, the assertion below will fail.
        # Let's try to find the comment in the response.
        comments_in_response = []
        if "comments" in comment_response_data:
            comments_in_response = comment_response_data["comments"]
        elif "comment" in comment_response_data:
            comments_in_response = [comment_response_data["comment"]]
        else:
            # Try to find a list of comments anywhere
            pass

    # Assert that the comment body is in the list
    found_comment = False
    for c in comments_in_response:
        if c.get("body") == comment_body:
            found_comment = True
            break
    
    assert found_comment, f"Created comment not found in response comments list. Response: {comment_response_data}"

    # 5. Retrieve comments via GET /articles/{slug}/comments
    get_comments_resp = requests.get(f"{BASE_URL}/articles/{slug}/comments", headers=auth_headers)
    assert get_comments_resp.status_code == 200, f"Failed to retrieve comments: {get_comments_resp.text}"
    
    comments_data = get_comments_resp.json()
    # MultipleCommentsResponse schema: { "comments": [ ... ] }
    retrieved_comments = comments_data.get("comments", [])

    # 6. Assert the retrieved comment matches the body of the comment that was created
    found_retrieved_comment = False
    for c in retrieved_comments:
        if c.get("body") == comment_body:
            found_retrieved_comment = True
            break
            
    assert found_retrieved_comment, f"Created comment not found in retrieved comments list. Retrieved: {retrieved_comments}"
