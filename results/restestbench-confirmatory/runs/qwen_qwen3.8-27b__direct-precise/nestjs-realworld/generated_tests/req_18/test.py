import pytest
import requests


def test_taglist_simple_array_handling():
    base_url = "http://localhost:3000/api"
    
    # Step 1: Create a user
    user_payload = {
        "user": {
            "username": "taglistuser1",
            "email": "taglistuser1@test.com",
            "password": "pass123"
        }
    }
    
    # Try to create user, if already exists, login
    response = requests.post(f"{base_url}/users", json=user_payload)
    if response.status_code == 201:
        token = response.json()["user"]["token"]
    elif response.status_code == 422:
        # User already exists, login instead
        login_payload = {
            "user": {
                "email": "taglistuser1@test.com",
                "password": "pass123"
            }
        }
        login_response = requests.post(f"{base_url}/users/login", json=login_payload)
        assert login_response.status_code == 200, f"Login failed: {login_response.text}"
        token = login_response.json()["user"]["token"]
    else:
        pytest.fail(f"Unexpected response when creating user: {response.status_code} - {response.text}")
    
    headers = {"Authorization": f"Token {token}"}
    
    # Step 2: Create an article with tagList ['tag1', 'tag2', 'tag3']
    article_payload = {
        "article": {
            "title": "Multi Tag Article",
            "description": "An article with multiple tags",
            "body": "This is the body of the multi tag article",
            "tagList": ["tag1", "tag2", "tag3"]
        }
    }
    
    response = requests.post(f"{base_url}/articles", json=article_payload, headers=headers)
    assert response.status_code == 201, f"Failed to create article: {response.status_code} - {response.text}"
    
    article_data = response.json()
    slug = article_data["slug"]
    assert slug is not None, "Slug not found in article creation response"
    
    # Step 3: GET the article and verify tagList
    response = requests.get(f"{base_url}/articles/{slug}")
    assert response.status_code == 200, f"Failed to get article: {response.status_code} - {response.text}"
    
    article_response = response.json()
    assert "article" in article_response, "Response does not contain 'article' key"
    
    article = article_response["article"]
    assert "tagList" in article, "Article does not contain 'tagList'"
    
    tag_list = article["tagList"]
    assert isinstance(tag_list, list), f"tagList is not a list, got {type(tag_list)}"
    assert tag_list == ["tag1", "tag2", "tag3"], f"tagList does not match expected value: {tag_list}"
    
    # Step 4: Create another article with empty tagList []
    article_payload_empty = {
        "article": {
            "title": "Empty Tag Article",
            "description": "An article with no tags",
            "body": "This is the body of the empty tag article",
            "tagList": []
        }
    }
    
    response = requests.post(f"{base_url}/articles", json=article_payload_empty, headers=headers)
    assert response.status_code == 201, f"Failed to create article with empty tagList: {response.status_code} - {response.text}"
    
    article_data_empty = response.json()
    slug_empty = article_data_empty["slug"]
    assert slug_empty is not None, "Slug not found in article creation response for empty tag article"
    
    # Step 5: GET the article with empty tagList and verify
    response = requests.get(f"{base_url}/articles/{slug_empty}")
    assert response.status_code == 200, f"Failed to get article with empty tagList: {response.status_code} - {response.text}"
    
    article_response_empty = response.json()
    assert "article" in article_response_empty, "Response does not contain 'article' key"
    
    article_empty = article_response_empty["article"]
    assert "tagList" in article_empty, "Article does not contain 'tagList'"
    
    tag_list_empty = article_empty["tagList"]
    assert isinstance(tag_list_empty, list), f"tagList is not a list, got {type(tag_list_empty)}"
    assert tag_list_empty == [], f"tagList is not an empty array: {tag_list_empty}"
