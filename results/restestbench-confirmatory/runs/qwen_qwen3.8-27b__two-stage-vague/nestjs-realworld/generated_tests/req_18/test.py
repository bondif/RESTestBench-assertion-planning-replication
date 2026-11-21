```python
import pytest
import requests
import uuid

BASE_URL = "http://localhost:3000/api"


def _unique_suffix():
    return uuid.uuid4().hex[:8]


def _register_user():
    suffix = _unique_suffix()
    username = f"testuser_{suffix}"
    email = f"test_{suffix}@example.com"
    password = "password123"
    resp = requests.post(
        f"{BASE_URL}/users",
        json={"user": {"username": username, "email": email, "password": password}},
    )
    assert resp.status_code == 201, f"User registration failed: {resp.status_code} {resp.text}"
    data = resp.json()
    assert "user" in data
    token = data["user"]["token"]
    return token, username


def _create_article(token, title, description, body, tag_list):
    resp = requests.post(
        f"{BASE_URL}/articles",
        headers={"Authorization": f"Token {token}"},
        json={"article": {"title": title, "description": description, "body": body, "tagList": tag_list}},
    )
    assert resp.status_code == 201, f"Article creation failed: {resp.status_code} {resp.text}"
    return resp.json()


def _assert_tag_list_is_array_of_strings(tag_list, context=""):
    assert isinstance(tag_list, list), f"tagList is not a list in {context}: {type(tag_list)}"
    for item in tag_list:
        assert isinstance(item, str), f"tagList contains non-string item in {context}: {item!r}"


def test_article_tag_list_persisted_as_simple_array():
    token, username = _register_user()
    suffix = _unique_suffix()
    title = f"Test Article {suffix}"
    description = f"Description {suffix}"
    body = f"Body {suffix}"
    tag_list = [f"tag1_{suffix}", f"tag2_{suffix}"]

    # POST /articles
    create_resp = _create_article(token, title, description, body, tag_list)
    assert "tagList" in create_resp, "tagList missing in POST /articles response"
    _assert_tag_list_is_array_of_strings(create_resp["tagList"], "POST /articles")
    slug = create_resp["slug"]
    assert slug, "slug missing in POST /articles response"

    # GET /articles/{slug}
    get_single_resp = requests.get(f"{BASE_URL}/articles/{slug}")
    assert get_single_resp.status_code == 200, f"GET /articles/{{slug}} failed: {get_single_resp.status_code}"
    single_data = get_single_resp.json()
    assert "article" in single_data, "article missing in GET /articles/{slug} response"
    article = single_data["article"]
    assert "tagList" in article, "tagList missing in GET /articles/{slug} article"
    _assert_tag_list_is_array_of_strings(article["tagList"], "GET /articles/{slug}")

    # GET /articles (filter by author to ensure our article is included)
    get_list_resp = requests.get(f"{BASE_URL}/articles", params={"author": username})
    assert get_list_resp.status_code == 200, f"GET /articles failed: {get_list_resp.status_code}"
    list_data = get_list_resp.json()
    assert "articles" in list_data, "articles missing in GET /articles response"
    articles = list_data["articles"]
    assert len(articles) > 0, "No articles returned in GET /articles"
    for art in articles:
        assert "tagList" in art, "tagList missing in GET /articles article"
        _assert_tag_list_is_array_of_strings(art["tagList"], "GET /articles")

    # GET /articles/feed
    feed_resp = requests.get(
        f"{BASE_URL}/articles/feed",
        headers={"Authorization": f"Token {token}"},
    )
    assert feed_resp.status_code == 200, f"GET /articles/feed failed: {feed_resp.status_code}"
    feed_data = feed_resp.json()
    assert "articles" in feed_data, "articles missing in GET /articles/feed response"
    for art in feed_data["articles"]:
        assert "tagList" in art, "tagList missing in GET /articles/feed article"
        _assert_tag_list_is_array_of_strings(art["tagList"], "GET /articles/feed")

    # PUT /articles/{slug}
    put_resp = requests.put(
        f"{BASE_URL}/articles/{slug}",
        headers={"Authorization": f"Token {token}"},
        json={"article": {"title": f"Updated Title {suffix}", "description": description, "body": body}},
    )
    assert put_resp.status_code == 200, f"PUT /articles/{{slug}} failed: {put_resp.status_code}"
    put_data = put_resp.json()
    assert "article" in put_data, "article missing in PUT /articles/{slug} response"
    put_article = put_data["article"]
    assert "tagList" in put_article, "tagList missing in PUT /articles/{slug} article"
    _assert_tag_list_is_array_of_strings(put_article["tagList"], "PUT /articles/{slug}")

    # POST /articles/{slug}/comments
    comment_resp = requests.post(
        f"{BASE_URL}/articles/{slug}/comments",
        headers={"Authorization": f"Token {token}"},
        json={"comment": {"body": f"Test comment {suffix}"}},
    )
    assert comment_resp.status_code in (200, 201), f"POST comment failed: {comment_resp.status_code}"
    comment_data = comment_resp.json()
    assert "article" in comment_data, "article missing in POST comment response"
    comment_article = comment_data["article"]
    assert "tagList" in comment_article, "tagList missing in POST comment article"
    _assert_tag_list_is_array_of_strings(comment_article["tagList"], "POST /articles/{slug}/comments")
    comments = comment_article.get("comments", [])
    assert len(comments) > 0, "No comments in POST comment response"
    comment_id = comments[0]["id"]

    # DELETE /articles/{slug}/comments/{id}
    delete_comment_resp = requests.delete(
        f"{BASE_URL}/articles/{slug}/comments/{comment_id}",
        headers={"Authorization": f"Token {token}"},
    )
    assert delete_comment_resp.status_code == 200, f"DELETE comment failed: {delete_comment_resp.status_code}"
