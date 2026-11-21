import pytest
import requests
import uuid


BASE_URL = "http://localhost:3000/api"


def generate_unique_email():
    return f"test_{uuid.uuid4().hex[:8]}@example.com"


def generate_unique_username():
    return f"testuser_{uuid.uuid4().hex[:8]}"


def test_article_tag_filtering():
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
    
    # Step 2: Create article1 with title 'First Tagged Article' and tagList ['javascript', 'testing']
    article1_response = requests.post(
        f"{BASE_URL}/articles",
        headers=auth_headers,
        json={
            "article": {
                "title": "First Tagged Article",
                "description": "This is the first tagged article",
                "body": "Body of the first tagged article",
                "tagList": ["javascript", "testing"]
            }
        }
    )
    
    assert article1_response.status_code == 201, f"Article 1 creation failed: {article1_response.text}"
    article1_data = article1_response.json()
    assert article1_data["title"] == "First Tagged Article"
    assert set(article1_data["tagList"]) == {"javascript", "testing"}
    
    # Step 3: Create article2 with title 'Second Tagged Article' and tagList ['python', 'testing']
    article2_response = requests.post(
        f"{BASE_URL}/articles",
        headers=auth_headers,
        json={
            "article": {
                "title": "Second Tagged Article",
                "description": "This is the second tagged article",
                "body": "Body of the second tagged article",
                "tagList": ["python", "testing"]
            }
        }
    )
    
    assert article2_response.status_code == 201, f"Article 2 creation failed: {article2_response.text}"
    article2_data = article2_response.json()
    assert article2_data["title"] == "Second Tagged Article"
    assert set(article2_data["tagList"]) == {"python", "testing"}
    
    # Step 4: Create article3 with title 'No Match Article' and tagList ['ruby']
    article3_response = requests.post(
        f"{BASE_URL}/articles",
        headers=auth_headers,
        json={
            "article": {
                "title": "No Match Article",
                "description": "This article has no matching tags",
                "body": "Body of the no match article",
                "tagList": ["ruby"]
            }
        }
    )
    
    assert article3_response.status_code == 201, f"Article 3 creation failed: {article3_response.text}"
    article3_data = article3_response.json()
    assert article3_data["title"] == "No Match Article"
    assert article3_data["tagList"] == ["ruby"]
    
    # Step 5: GET /api/articles?tag=javascript
    # Verify articlesCount is 1 and articles array contains only 'First Tagged Article'
    js_response = requests.get(
        f"{BASE_URL}/articles",
        params={"tag": "javascript"}
    )
    
    assert js_response.status_code == 200, f"GET articles with tag=javascript failed: {js_response.text}"
    js_data = js_response.json()
    assert "articles" in js_data
    assert "articlesCount" in js_data
    assert js_data["articlesCount"] == 1, f"Expected articlesCount to be 1, got {js_data['articlesCount']}"
    assert len(js_data["articles"]) == 1, f"Expected 1 article, got {len(js_data['articles'])}"
    assert js_data["articles"][0]["title"] == "First Tagged Article", \
        f"Expected 'First Tagged Article', got '{js_data['articles'][0]['title']}'"
    
    # Step 6: GET /api/articles?tag=testing
    # Verify articlesCount is 2 and articles array contains both 'First Tagged Article' and 'Second Tagged Article'
    testing_response = requests.get(
        f"{BASE_URL}/articles",
        params={"tag": "testing"}
    )
    
    assert testing_response.status_code == 200, f"GET articles with tag=testing failed: {testing_response.text}"
    testing_data = testing_response.json()
    assert "articles" in testing_data
    assert "articlesCount" in testing_data
    assert testing_data["articlesCount"] == 2, f"Expected articlesCount to be 2, got {testing_data['articlesCount']}"
    assert len(testing_data["articles"]) == 2, f"Expected 2 articles, got {len(testing_data['articles'])}"
    
    titles = [article["title"] for article in testing_data["articles"]]
    assert "First Tagged Article" in titles, f"'First Tagged Article' not found in titles: {titles}"
    assert "Second Tagged Article" in titles, f"'Second Tagged Article' not found in titles: {titles}"
    
    # Step 7: GET /api/articles?tag=nonexistent
    # Verify articlesCount is 0
    nonexistent_response = requests.get(
        f"{BASE_URL}/articles",
        params={"tag": "nonexistent"}
    )
    
    assert nonexistent_response.status_code == 200, f"GET articles with tag=nonexistent failed: {nonexistent_response.text}"
    nonexistent_data = nonexistent_response.json()
    assert "articles" in nonexistent_data
    assert "articlesCount" in nonexistent_data
    assert nonexistent_data["articlesCount"] == 0, f"Expected articlesCount to be 0, got {nonexistent_data['articlesCount']}"
    assert len(nonexistent_data["articles"]) == 0, f"Expected 0 articles, got {len(nonexistent_data['articles'])}"
