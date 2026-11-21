import pytest
import requests

BASE_URL = "http://localhost:3000/api"


def test_delete_article_flow():
    # Step 1: Create a user
    user_payload = {
        "user": {
            "username": "deleteuser1",
            "email": "deleteuser1@test.com",
            "password": "pass123"
        }
    }
    
    # Try to create user, if already exists, login
    create_user_resp = requests.post(f"{BASE_URL}/users", json=user_payload)
    
    if create_user_resp.status_code == 201:
        token = create_user_resp.json()["user"]["token"]
    elif create_user_resp.status_code == 422:
        # User already exists, login instead
        login_payload = {
            "user": {
                "email": "deleteuser1@test.com",
                "password": "pass123"
            }
        }
        login_resp = requests.post(f"{BASE_URL}/users/login", json=login_payload)
        assert login_resp.status_code in [200, 201], f"Login failed: {login_resp.text}"
        token = login_resp.json()["user"]["token"]
    else:
        pytest.fail(f"Unexpected response when creating user: {create_user_resp.status_code} - {create_user_resp.text}")
    
    # Step 2: Create an article
    article_payload = {
        "article": {
            "title": "Article To Delete",
            "description": "This is a test article to be deleted",
            "body": "This is the body of the test article."
        }
    }
    
    headers = {"Authorization": f"Token {token}"}
    
    create_article_resp = requests.post(f"{BASE_URL}/articles", json=article_payload, headers=headers)
    assert create_article_resp.status_code == 201, f"Failed to create article: {create_article_resp.text}"
    
    article_data = create_article_resp.json()
    slug = article_data["slug"]
    assert slug is not None and len(slug) > 0, "Slug was not returned in article creation response"
    
    # Step 3: Verify the article can be retrieved via GET /api/articles/{slug}
    get_article_resp = requests.get(f"{BASE_URL}/articles/{slug}")
    assert get_article_resp.status_code == 200, f"Failed to retrieve article: {get_article_resp.text}"
    
    article_response = get_article_resp.json()
    assert "article" in article_response, "Response should contain 'article' key"
    assert article_response["article"]["slug"] == slug, "Retrieved article slug does not match"
    assert article_response["article"]["title"] == "Article To Delete", "Retrieved article title does not match"
    
    # Step 4: Delete the article via DELETE /api/articles/{slug}
    delete_article_resp = requests.delete(f"{BASE_URL}/articles/{slug}", headers=headers)
    assert delete_article_resp.status_code == 200, f"Failed to delete article: {delete_article_resp.text}"
    
    # Step 5: Attempt to GET the article by slug again
    # Verify the response status is 200 with an empty object {}
    get_deleted_article_resp = requests.get(f"{BASE_URL}/articles/{slug}")
    assert get_deleted_article_resp.status_code == 200, f"Expected 200 for deleted article, got {get_deleted_article_resp.status_code}"
    
    # The implementation returns empty object for deleted articles
    deleted_article_data = get_deleted_article_resp.json()
    assert deleted_article_data == {}, f"Expected empty object for deleted article, got: {deleted_article_data}"
