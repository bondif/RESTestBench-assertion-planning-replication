import pytest
import requests
import uuid
import re

BASE_URL = "http://localhost:3000/api"


def test_article_slugs_unique_with_random_suffix():
    # Register a new user to get a token
    username = f"user_{uuid.uuid4().hex[:8]}"
    email = f"{username}@example.com"
    password = "password123"

    register_resp = requests.post(
        f"{BASE_URL}/users",
        json={"user": {"username": username, "email": email, "password": password}}
    )
    assert register_resp.status_code == 201, f"Registration failed: {register_resp.text}"
    token = register_resp.json()["user"]["token"]
    headers = {"Authorization": f"Token {token}"}

    # Create two articles with the same title to test slug uniqueness
    title = f"Test Article {uuid.uuid4().hex[:8]}"
    description = "Test description"
    body = "Test body"

    # Create first article
    article1_resp = requests.post(
        f"{BASE_URL}/articles",
        json={"article": {"title": title, "description": description, "body": body}},
        headers=headers
    )
    assert article1_resp.status_code == 201, f"First article creation failed: {article1_resp.text}"
    article1 = article1_resp.json()
    slug1 = article1["slug"]

    # Create second article with same title
    article2_resp = requests.post(
        f"{BASE_URL}/articles",
        json={"article": {"title": title, "description": description, "body": body}},
        headers=headers
    )
    assert article2_resp.status_code == 201, f"Second article creation failed: {article2_resp.text}"
    article2 = article2_resp.json()
    slug2 = article2["slug"]

    # Assert slugs are unique
    assert slug1 != slug2, f"Article slugs are not unique: {slug1} == {slug2}"

    # Assert slugs include a random suffix
    # The slug should contain the title part and a random suffix
    # Check that the slug is not just the title (which would be the same for both)
    # and that it contains some random component
    # A common pattern is title-suffix or title_suffix
    # We'll check that the slug differs from the base title and contains alphanumeric characters
    # that suggest a random component
    
    # Verify that the slug contains a random suffix by checking it's different from a simple slug
    # and that it matches a pattern that includes random characters
    # For this test, we'll verify that the slug is not just the title and contains
    # additional characters that are likely random
    
    # Check that the slug is not exactly the title (which would indicate no suffix)
    title_slug = re.sub(r'[^a-z0-9]+', '-', title.lower()).strip('-')
    
    # The slug should contain the title part but also have a random suffix
    # We'll verify that the slug is different from the base title slug
    assert slug1 != title_slug, f"First slug {slug1} does not contain a random suffix (matches base title slug {title_slug})"
    assert slug2 != title_slug, f"Second slug {slug2} does not contain a random suffix (matches base title slug {title_slug})"
    
    # Additionally, verify that the slugs contain some random component
    # by checking that they have characters beyond just the title
    # This is a heuristic check - the slugs should have additional random characters
    assert len(slug1) > len(title_slug), f"First slug {slug1} does not appear to have a random suffix"
    assert len(slug2) > len(title_slug), f"Second slug {slug2} does not appear to have a random suffix"
