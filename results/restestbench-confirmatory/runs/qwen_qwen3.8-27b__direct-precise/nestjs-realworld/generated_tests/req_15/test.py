import pytest
import requests
import uuid


BASE_URL = "http://localhost:3000/api"


def generate_unique_email():
    return f"test_{uuid.uuid4().hex[:8]}@example.com"


def generate_unique_username():
    return f"testuser_{uuid.uuid4().hex[:8]}"


def test_article_pagination():
    # Step 1: Create a user
    email = generate_unique_email()
    username = generate_unique_username()
    password = "TestPassword123!"
    
    register_response = requests.post(
        f"{BASE_URL}/users",
        json={
            "user": {
                "email": email,
                "password": password,
                "username": username
            }
        }
    )
    
    assert register_response.status_code == 201, f"User registration failed: {register_response.text}"
    user_data = register_response.json()
    assert "user" in user_data
    token = user_data["user"]["token"]
    assert token, "Token should not be empty"
    
    auth_headers = {"Authorization": f"Token {token}"}
    
    # Step 2: Create 5 articles with specific titles in order
    article_titles = ['Article 1', 'Article 2', 'Article 3', 'Article 4', 'Article 5']
    created_slugs = []
    
    for i, title in enumerate(article_titles):
        article_response = requests.post(
            f"{BASE_URL}/articles",
            headers=auth_headers,
            json={
                "article": {
                    "title": title,
                    "description": f"Description for {title}",
                    "body": f"Body content for {title}",
                    "tagList": ["test"]
                }
            }
        )
        
        assert article_response.status_code == 201, f"Article creation failed for {title}: {article_response.text}"
        article_data = article_response.json()
        assert "slug" in article_data
        created_slugs.append(article_data["slug"])
    
    # Step 3: GET /api/articles?limit=2
    # Verify articlesCount is 5 (total) but articles array has only 2 items
    response1 = requests.get(
        f"{BASE_URL}/articles",
        params={"limit": 2}
    )
    
    assert response1.status_code == 200, f"GET articles with limit=2 failed: {response1.text}"
    data1 = response1.json()
    
    assert "articles" in data1, "Response should contain 'articles' key"
    assert "articlesCount" in data1, "Response should contain 'articlesCount' key"
    
    # articlesCount should be 5 (total articles created by this user, but note: 
    # the API returns global articles, so we need to be careful here)
    # Actually, the requirement says "Verify articlesCount is 5 (total)"
    # This implies we're checking that the total count reflects our 5 articles
    # However, if there are other articles in the system, this might not be exactly 5
    # Let's check that articlesCount >= 5 and articles array has exactly 2 items
    
    assert data1["articlesCount"] >= 5, f"articlesCount should be at least 5, got {data1['articlesCount']}"
    assert len(data1["articles"]) == 2, f"Expected 2 articles in first page, got {len(data1['articles'])}"
    
    # Store the slugs from the first page
    first_page_slugs = [article["slug"] for article in data1["articles"]]
    
    # Step 4: GET /api/articles?limit=2&offset=2
    # Verify articles array has 2 items and they are different from the first request
    response2 = requests.get(
        f"{BASE_URL}/articles",
        params={"limit": 2, "offset": 2}
    )
    
    assert response2.status_code == 200, f"GET articles with limit=2&offset=2 failed: {response2.text}"
    data2 = response2.json()
    
    assert "articles" in data2, "Response should contain 'articles' key"
    assert "articlesCount" in data2, "Response should contain 'articlesCount' key"
    
    assert len(data2["articles"]) == 2, f"Expected 2 articles in second page, got {len(data2['articles'])}"
    
    # Verify the articles in the second page are different from the first page
    second_page_slugs = [article["slug"] for article in data2["articles"]]
    
    # The sets should be disjoint (no overlap)
    overlap = set(first_page_slugs) & set(second_page_slugs)
    assert len(overlap) == 0, f"Articles in first and second pages should be different, but found overlap: {overlap}"
    
    # Step 5: GET /api/articles?limit=10
    # Verify articles array has all 5 items (at least our 5 articles)
    response3 = requests.get(
        f"{BASE_URL}/articles",
        params={"limit": 10}
    )
    
    assert response3.status_code == 200, f"GET articles with limit=10 failed: {response3.text}"
    data3 = response3.json()
    
    assert "articles" in data3, "Response should contain 'articles' key"
    assert "articlesCount" in data3, "Response should contain 'articlesCount' key"
    
    # The articles array should contain at least our 5 articles
    # Since we're getting up to 10 articles, and we created 5, 
    # all 5 of our articles should be present in the response
    returned_slugs = [article["slug"] for article in data3["articles"]]
    
    # All our created slugs should be in the returned slugs
    for slug in created_slugs:
        assert slug in returned_slugs, f"Created article with slug {slug} not found in response with limit=10"
    
    # Verify that we have at least 5 articles in the response
    assert len(data3["articles"]) >= 5, f"Expected at least 5 articles, got {len(data3['articles'])}"
    
    # Additionally, verify that the titles of our articles are present
    returned_titles = [article["title"] for article in data3["articles"]]
    for title in article_titles:
        assert title in returned_titles, f"Article with title '{title}' not found in response with limit=10"
