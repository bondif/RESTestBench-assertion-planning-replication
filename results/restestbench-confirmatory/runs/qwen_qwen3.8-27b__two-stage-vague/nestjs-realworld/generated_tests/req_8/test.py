import pytest
import requests
import uuid

BASE_URL = "http://localhost:3000/api"


def test_comment_deletion_removes_comment_from_article_comments_list():
    # Setup: Create a unique user
    unique_id = str(uuid.uuid4())
    username = f"testuser_{unique_id}"
    email = f"test_{unique_id}@example.com"
    password = "password123"

    # Register user
    register_resp = requests.post(
        f"{BASE_URL}/users",
        json={"user": {"username": username, "email": email, "password": password}}
    )
    assert register_resp.status_code == 201, f"Registration failed: {register_resp.text}"
    token = register_resp.json()["user"]["token"]
    headers = {"Authorization": f"Token {token}"}

    # Create an article
    article_title = f"Test Article {unique_id}"
    article_desc = "Test description"
    article_body = "Test body"
    create_article_resp = requests.post(
        f"{BASE_URL}/articles",
        headers=headers,
        json={"article": {"title": article_title, "description": article_desc, "body": article_body}}
    )
    assert create_article_resp.status_code == 201, f"Article creation failed: {create_article_resp.text}"
    article = create_article_resp.json()
    slug = article["slug"]

    # Create a comment
    comment_body = "Test comment"
    create_comment_resp = requests.post(
        f"{BASE_URL}/articles/{slug}/comments",
        headers=headers,
        json={"comment": {"body": comment_body}}
    )
    assert create_comment_resp.status_code in [200, 201], f"Comment creation failed: {create_comment_resp.text}"
    comment = create_comment_resp.json()["article"]["comments"][0]
    comment_id = comment["id"]

    # Assertion 1: The comment created in the setup is present in the article's comments list before deletion.
    get_comments_before_resp = requests.get(
        f"{BASE_URL}/articles/{slug}/comments",
        headers=headers
    )
    assert get_comments_before_resp.status_code == 200, f"GET comments before deletion failed: {get_comments_before_resp.text}"
    comments_before = get_comments_before_resp.json()["comments"]
    comment_ids_before = [c["id"] for c in comments_before]
    assert comment_id in comment_ids_before, "Comment not found in comments list before deletion"

    # Delete the comment
    delete_resp = requests.delete(
        f"{BASE_URL}/articles/{slug}/comments/{comment_id}",
        headers=headers
    )

    # Assertion 2: The DELETE /articles/{slug}/comments/{id} operation returns a 200 status code.
    assert delete_resp.status_code == 200, f"DELETE comment failed: {delete_resp.text}"

    # Assertion 3: The response body of the DELETE operation contains an 'article' object.
    delete_data = delete_resp.json()
    assert "article" in delete_data, "DELETE response does not contain 'article' object"

    # Assertion 4: The 'article' object in the DELETE response contains a 'comments' array.
    article_obj = delete_data["article"]
    assert "comments" in article_obj, "Article object in DELETE response does not contain 'comments' array"
    assert isinstance(article_obj["comments"], list), "'comments' is not an array"

    # Assertion 5: The deleted comment's ID is not present in the 'comments' array of the DELETE response.
    comment_ids_after_delete = [c["id"] for c in article_obj["comments"]]
    assert comment_id not in comment_ids_after_delete, "Deleted comment ID still present in DELETE response comments"

    # Subsequent GET comments
    get_comments_after_resp = requests.get(
        f"{BASE_URL}/articles/{slug}/comments",
        headers=headers
    )

    # Assertion 6: A subsequent GET /articles/{slug}/comments operation returns a 200 status code.
    assert get_comments_after_resp.status_code == 200, f"GET comments after deletion failed: {get_comments_after_resp.text}"

    # Assertion 7: The response body of the GET comments operation contains a 'comments' array.
    get_data_after = get_comments_after_resp.json()
    assert "comments" in get_data_after, "GET response does not contain 'comments' array"
    assert isinstance(get_data_after["comments"], list), "'comments' is not an array"

    # Assertion 8: The deleted comment's ID is not present in the 'comments' array of the GET response.
    comment_ids_after_get = [c["id"] for c in get_data_after["comments"]]
    assert comment_id not in comment_ids_after_get, "Deleted comment ID still present in GET response comments"
