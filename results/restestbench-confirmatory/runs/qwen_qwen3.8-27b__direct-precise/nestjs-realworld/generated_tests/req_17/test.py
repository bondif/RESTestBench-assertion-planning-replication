import pytest
import requests


BASE_URL = "http://localhost:3000/api"


def test_author_article_relationship():
    """
    Test that articles are correctly associated with their authors.
    Creates two users, each creates an article, then verifies that
    filtering by author returns only that author's articles.
    """
    
    # Step 1: Create user1
    user1_data = {
        "user": {
            "username": "articleauthor1",
            "email": "articleauthor1@test.com",
            "password": "pass123"
        }
    }
    response = requests.post(f"{BASE_URL}/users", json=user1_data)
    assert response.status_code == 201, f"Expected 201 for user1 creation, got {response.status_code}: {response.text}"
    user1_response = response.json()
    assert "user" in user1_response
    user1_token = user1_response["user"]["token"]
    assert user1_response["user"]["username"] == "articleauthor1"
    assert user1_response["user"]["email"] == "articleauthor1@test.com"
    
    # Step 2: Create user2
    user2_data = {
        "user": {
            "username": "articleauthor2",
            "email": "articleauthor2@test.com",
            "password": "pass123"
        }
    }
    response = requests.post(f"{BASE_URL}/users", json=user2_data)
    assert response.status_code == 201, f"Expected 201 for user2 creation, got {response.status_code}: {response.text}"
    user2_response = response.json()
    assert "user" in user2_response
    user2_token = user2_response["user"]["token"]
    assert user2_response["user"]["username"] == "articleauthor2"
    assert user2_response["user"]["email"] == "articleauthor2@test.com"
    
    # Step 3: User1 creates article 'User1 Article'
    article1_data = {
        "article": {
            "title": "User1 Article",
            "description": "Article created by user1",
            "body": "This is the body of user1's article"
        }
    }
    headers1 = {"Authorization": f"Token {user1_token}"}
    response = requests.post(f"{BASE_URL}/articles", json=article1_data, headers=headers1)
    assert response.status_code == 201, f"Expected 201 for article1 creation, got {response.status_code}: {response.text}"
    article1_response = response.json()
    assert "title" in article1_response
    assert article1_response["title"] == "User1 Article"
    assert "slug" in article1_response
    
    # Step 4: User2 creates article 'User2 Article'
    article2_data = {
        "article": {
            "title": "User2 Article",
            "description": "Article created by user2",
            "body": "This is the body of user2's article"
        }
    }
    headers2 = {"Authorization": f"Token {user2_token}"}
    response = requests.post(f"{BASE_URL}/articles", json=article2_data, headers=headers2)
    assert response.status_code == 201, f"Expected 201 for article2 creation, got {response.status_code}: {response.text}"
    article2_response = response.json()
    assert "title" in article2_response
    assert article2_response["title"] == "User2 Article"
    assert "slug" in article2_response
    
    # Step 5: GET /api/articles?author=articleauthor1
    response = requests.get(f"{BASE_URL}/articles", params={"author": "articleauthor1"})
    assert response.status_code == 200, f"Expected 200 for articles by author1, got {response.status_code}: {response.text}"
    articles_response = response.json()
    assert "articles" in articles_response
    assert "articlesCount" in articles_response
    assert articles_response["articlesCount"] == 1, f"Expected articlesCount to be 1, got {articles_response['articlesCount']}"
    assert len(articles_response["articles"]) == 1
    article = articles_response["articles"][0]
    assert article["title"] == "User1 Article"
    assert article["author"]["username"] == "articleauthor1"
    
    # Step 6: GET /api/articles?author=articleauthor2
    response = requests.get(f"{BASE_URL}/articles", params={"author": "articleauthor2"})
    assert response.status_code == 200, f"Expected 200 for articles by author2, got {response.status_code}: {response.text}"
    articles_response = response.json()
    assert "articles" in articles_response
    assert "articlesCount" in articles_response
    assert articles_response["articlesCount"] == 1, f"Expected articlesCount to be 1, got {articles_response['articlesCount']}"
    assert len(articles_response["articles"]) == 1
    article = articles_response["articles"][0]
    assert article["title"] == "User2 Article"
    assert article["author"]["username"] == "articleauthor2"
