import pytest
import requests
import uuid

BASE_URL = "http://localhost:3000/api"


def test_multiple_comments_unique_ids():
    # Register a new user
    unique_suffix = uuid.uuid4().hex[:8]
    username = f"testuser_{unique_suffix}"
    email = f"test_{unique_suffix}@example.com"
    password = "password123"

    register_resp = requests.post(
        f"{BASE_URL}/users",
        json={"user": {"username": username, "email": email, "password": password}}
    )
    assert register_resp.status_code == 201, f"Registration failed: {register_resp.text}"
    token = register_resp.json()["user"]["token"]
    headers = {"Authorization": f"Token {token}"}

    # Create an article
    article_title = f"Test Article {unique_suffix}"
    article_resp = requests.post(
        f"{BASE_URL}/articles",
        headers=headers,
        json={"article": {"title": article_title, "description": "desc", "body": "body"}}
    )
    assert article_resp.status_code == 201, f"Article creation failed: {article_resp.text}"
    slug = article_resp.json()["slug"]

    # Create first comment
    comment1_body = "First comment"
    resp1 = requests.post(
        f"{BASE_URL}/articles/{slug}/comments",
        headers=headers,
        json={"comment": {"body": comment1_body}}
    )
    assert resp1.status_code in (200, 201), f"First comment creation failed: {resp1.text}"
    data1 = resp1.json()
    # The response is ArticleWithCommentsResponse: {"article": {..., "comments": [...]}}
    # The newly created comment should be in the comments array. We need to find it.
    # Since we just created it, it should be the last one or we can match by body.
    comments1 = data1["article"]["comments"]
    # Find the comment with the matching body
    comment1_obj = None
    for c in comments1:
        if c["body"] == comment1_body:
            comment1_obj = c
            break
    assert comment1_obj is not None, "First comment not found in response"
    assert isinstance(comment1_obj["id"], int), "First comment ID is not an integer"
    id1 = comment1_obj["id"]

    # Create second comment
    comment2_body = "Second comment"
    resp2 = requests.post(
        f"{BASE_URL}/articles/{slug}/comments",
        headers=headers,
        json={"comment": {"body": comment2_body}}
    )
    assert resp2.status_code in (200, 201), f"Second comment creation failed: {resp2.text}"
    data2 = resp2.json()
    comments2 = data2["article"]["comments"]
    comment2_obj = None
    for c in comments2:
        if c["body"] == comment2_body:
            comment2_obj = c
            break
    assert comment2_obj is not None, "Second comment not found in response"
    assert isinstance(comment2_obj["id"], int), "Second comment ID is not an integer"
    id2 = comment2_obj["id"]

    # Assert IDs are different
    assert id1 != id2, "Comment IDs are not unique"

    # Retrieve comments for the article
    get_comments_resp = requests.get(
        f"{BASE_URL}/articles/{slug}/comments",
        headers=headers
    )
    assert get_comments_resp.status_code == 200, f"Get comments failed: {get_comments_resp.text}"
    comments_list = get_comments_resp.json()["comments"]
    
    # Assert both comments are in the list
    retrieved_ids = [c["id"] for c in comments_list]
    assert id1 in retrieved_ids, "First comment ID not in retrieved comments"
    assert id2 in retrieved_ids, "Second comment ID not in retrieved comments"
