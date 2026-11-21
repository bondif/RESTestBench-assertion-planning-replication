import pytest
import requests
import uuid


BASE_URL = "http://localhost:3000/api"


def test_duplicate_title_articles_get_different_slugs():
    """
    Test that creating two articles with the same title results in different slugs
    due to random suffix appended by the slugify function.
    """
    # Step 1: Create user1
    username = "sluguser1"
    email = "sluguser1@test.com"
    password = "pass123"
    
    # Try to create the user; if it already exists, log in instead
    create_user_response = requests.post(
        f"{BASE_URL}/users",
        json={
            "user": {
                "username": username,
                "email": email,
                "password": password
            }
        }
    )
    
    if create_user_response.status_code == 201:
        token = create_user_response.json()["user"]["token"]
    else:
        # User might already exist, try logging in
        login_response = requests.post(
            f"{BASE_URL}/users/login",
            json={
                "user": {
                    "email": email,
                    "password": password
                }
            }
        )
        assert login_response.status_code in [200, 201], f"Failed to login: {login_response.text}"
        token = login_response.json()["user"]["token"]
    
    # Step 2: Create first article with title 'Duplicate Title Article'
    article_title = "Duplicate Title Article"
    article_body = "This is the body of the first duplicate title article."
    article_description = "First article with duplicate title"
    
    create_article1_response = requests.post(
        f"{BASE_URL}/articles",
        headers={"Authorization": f"Token {token}"},
        json={
            "article": {
                "title": article_title,
                "description": article_description,
                "body": article_body
            }
        }
    )
    
    assert create_article1_response.status_code == 201, f"First article creation failed: {create_article1_response.text}"
    article1_data = create_article1_response.json()
    slug1 = article1_data["slug"]
    
    # Step 3: Create second article with the SAME title
    article_body2 = "This is the body of the second duplicate title article."
    article_description2 = "Second article with duplicate title"
    
    create_article2_response = requests.post(
        f"{BASE_URL}/articles",
        headers={"Authorization": f"Token {token}"},
        json={
            "article": {
                "title": article_title,
                "description": article_description2,
                "body": article_body2
            }
        }
    )
    
    assert create_article2_response.status_code == 201, f"Second article creation failed: {create_article2_response.text}"
    article2_data = create_article2_response.json()
    slug2 = article2_data["slug"]
    
    # Step 4: Verify both slugs are different
    assert slug1 != slug2, f"Slugs should be different but both are: {slug1}"
    
    # Step 5: Verify both slugs start with 'duplicate-title-article-'
    expected_prefix = "duplicate-title-article-"
    assert slug1.startswith(expected_prefix), f"Slug1 '{slug1}' should start with '{expected_prefix}'"
    assert slug2.startswith(expected_prefix), f"Slug2 '{slug2}' should start with '{expected_prefix}'"
    
    # Step 6: Verify the suffixes are different
    suffix1 = slug1[len(expected_prefix):]
    suffix2 = slug2[len(expected_prefix):]
    assert suffix1 != suffix2, f"Suffixes should be different but both are: {suffix1}"
    
    # Step 7: Verify the suffixes are non-empty (random suffix was appended)
    assert len(suffix1) > 0, f"Slug1 suffix should not be empty: '{slug1}'"
    assert len(suffix2) > 0, f"Slug2 suffix should not be empty: '{slug2}'"
