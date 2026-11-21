import pytest
import requests

BASE_URL = "http://localhost:3000/api"


def test_orphan_article_blocks_user_deletion():
    """
    Test that articles block user deletion (no CASCADE DELETE configured).
    
    Steps:
    1. Create user1 (username: 'orphanauthor1', email: 'orphanauthor1@test.com', password: 'pass123')
    2. User1 creates article with title 'Orphan Article Test'
    3. GET /api/articles and verify article exists with author username 'orphanauthor1'
    4. DELETE /api/users/orphanauthor1@test.com
    5. Verify response is 500 (FK constraint error)
    6. GET /api/articles again and verify article still exists
    """
    
    # Step 1: Create user1
    user_data = {
        "user": {
            "username": "orphanauthor1",
            "email": "orphanauthor1@test.com",
            "password": "pass123"
        }
    }
    
    response = requests.post(f"{BASE_URL}/users", json=user_data)
    assert response.status_code == 201, f"Expected 201 for user creation, got {response.status_code}: {response.text}"
    
    user_response = response.json()
    assert "user" in user_response, "Response should contain 'user' key"
    user = user_response["user"]
    assert user["username"] == "orphanauthor1", f"Expected username 'orphanauthor1', got {user['username']}"
    assert user["email"] == "orphanauthor1@test.com", f"Expected email 'orphanauthor1@test.com', got {user['email']}"
    assert "token" in user, "User response should contain a token"
    
    token = user["token"]
    auth_header = {"Authorization": f"Token {token}"}
    
    # Step 2: User1 creates article with title 'Orphan Article Test'
    article_data = {
        "article": {
            "title": "Orphan Article Test",
            "description": "Test article for orphan author scenario",
            "body": "This is a test article body for verifying FK constraint behavior."
        }
    }
    
    response = requests.post(f"{BASE_URL}/articles", json=article_data, headers=auth_header)
    assert response.status_code == 201, f"Expected 201 for article creation, got {response.status_code}: {response.text}"
    
    article_response = response.json()
    assert "title" in article_response, "Article response should contain 'title'"
    assert article_response["title"] == "Orphan Article Test", f"Expected title 'Orphan Article Test', got {article_response['title']}"
    
    # Step 3: GET /api/articles and verify article exists with author username 'orphanauthor1'
    response = requests.get(f"{BASE_URL}/articles", params={"author": "orphanauthor1"})
    assert response.status_code == 200, f"Expected 200 for GET articles, got {response.status_code}: {response.text}"
    
    articles_response = response.json()
    assert "articles" in articles_response, "Response should contain 'articles' key"
    articles = articles_response["articles"]
    
    # Find the article we just created
    found_article = None
    for article in articles:
        if article["title"] == "Orphan Article Test":
            found_article = article
            break
    
    assert found_article is not None, "Article 'Orphan Article Test' not found in GET /api/articles response"
    assert "author" in found_article, "Article should have an 'author' field"
    assert found_article["author"]["username"] == "orphanauthor1", \
        f"Expected author username 'orphanauthor1', got {found_article['author']['username']}"
    
    # Step 4: DELETE /api/users/orphanauthor1@test.com
    # Note: The API doesn't have a standard DELETE /users/{email} endpoint in the OpenAPI spec,
    # but the requirement specifies this endpoint. We'll attempt it as described.
    response = requests.delete(f"{BASE_URL}/users/orphanauthor1@test.com", headers=auth_header)
    
    # Step 5: Verify response is 500 (FK constraint error)
    assert response.status_code == 500, \
        f"Expected 500 for user deletion with existing articles (FK constraint), got {response.status_code}: {response.text}"
    
    # Step 6: GET /api/articles again and verify article still exists
    response = requests.get(f"{BASE_URL}/articles", params={"author": "orphanauthor1"})
    assert response.status_code == 200, f"Expected 200 for GET articles after failed deletion, got {response.status_code}: {response.text}"
    
    articles_response = response.json()
    assert "articles" in articles_response, "Response should contain 'articles' key"
    articles = articles_response["articles"]
    
    # Find the article again
    found_article = None
    for article in articles:
        if article["title"] == "Orphan Article Test":
            found_article = article
            break
    
    assert found_article is not None, "Article 'Orphan Article Test' should still exist after failed user deletion"
    assert "author" in found_article, "Article should have an 'author' field"
    assert found_article["author"]["username"] == "orphanauthor1", \
        f"Expected author username 'orphanauthor1', got {found_article['author']['username']}"
