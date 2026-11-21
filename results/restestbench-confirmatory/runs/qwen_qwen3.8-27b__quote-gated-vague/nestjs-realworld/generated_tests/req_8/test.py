import pytest
import requests
import uuid


BASE_URL = "http://localhost:3000/api"


def test_comment_deletion_removes_comment_from_article_comments_list():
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
    article_payload = {
        "article": {
            "title": article_title,
            "description": "Test description",
            "body": "Test body"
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
    comment_response = requests.post(f"{BASE_URL}/articles/{slug}/comments", json=comment_payload, headers=auth_headers)
    assert comment_response.status_code in [200, 201], f"Comment creation failed: {comment_response.text}"
    comment_data = comment_response.json()["article"]["comments"][0]
    comment_id = comment_data["id"]

    # Step 4: Verify the comment exists in the comments list
    get_comments_response = requests.get(f"{BASE_URL}/articles/{slug}/comments", headers=auth_headers)
    assert get_comments_response.status_code == 200, f"Failed to get comments: {get_comments_response.text}"
    comments_before = get_comments_response.json()["comments"]
    comment_ids_before = [c["id"] for c in comments_before]
    assert comment_id in comment_ids_before, "Comment not found in comments list before deletion"

    # Step 5: Delete the comment
    delete_response = requests.delete(f"{BASE_URL}/articles/{slug}/comments/{comment_id}", headers=auth_headers)
    assert delete_response.status_code == 200, f"Comment deletion failed: {delete_response.text}"

    # Step 6: Verify the comment is removed from the comments list
    get_comments_after_response = requests.get(f"{BASE_URL}/articles/{slug}/comments", headers=auth_headers)
    assert get_comments_after_response.status_code == 200, f"Failed to get comments after deletion: {get_comments_after_response.text}"
    comments_after = get_comments_after_response.json()["comments"]
    comment_ids_after = [c["id"] for c in comments_after]
    assert comment_id not in comment_ids_after, "Comment still present in comments list after deletion"
