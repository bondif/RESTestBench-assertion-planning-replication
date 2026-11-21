import pytest
import requests

BASE_URL = "http://localhost:3000/api"


def test_article_deletion_flow():
    # -------------------------------------------------
    # 1. Register a new user
    # -------------------------------------------------
    register_payload = {
        "user": {
            "username": "deleteuser1",
            "email": "deleteuser1@test.com",
            "password": "pass123",
        }
    }
    reg_resp = requests.post(f"{BASE_URL}/users", json=register_payload)
    assert reg_resp.status_code == 201, "User registration should return 201"
    reg_json = reg_resp.json()
    assert "user" in reg_json, "Response must contain a 'user' object"
    assert "token" in reg_json["user"], "User object must contain a token"
    token = reg_json["user"]["token"]

    # -------------------------------------------------
    # 2. Create an article (authenticated)
    # -------------------------------------------------
    article_payload = {
        "article": {
            "title": "Article To Delete",
            "description": "",
            "body": "",
        }
    }
    auth_headers = {"Authorization": f"Token {token}"}
    create_resp = requests.post(
        f"{BASE_URL}/articles", json=article_payload, headers=auth_headers
    )
    assert create_resp.status_code == 201, "Article creation should return 201"
    create_json = create_resp.json()
    assert "slug" in create_json, "Creation response must contain a slug"
    slug = create_json["slug"]

    # -------------------------------------------------
    # 3. Retrieve the newly created article
    # -------------------------------------------------
    get_resp = requests.get(f"{BASE_URL}/articles/{slug}")
    assert get_resp.status_code == 200, "GET article should return 200"
    get_json = get_resp.json()
    assert "article" in get_json, "GET response must contain an 'article' object"
    assert (
        get_json["article"]["slug"] == slug
    ), "Returned article slug must match the created slug"

    # -------------------------------------------------
    # 4. Delete the article (authenticated)
    # -------------------------------------------------
    del_resp = requests.delete(
        f"{BASE_URL}/articles/{slug}", headers=auth_headers
    )
    assert del_resp.status_code == 200, "DELETE article should return 200"

    # -------------------------------------------------
    # 5. Attempt to retrieve the deleted article
    # -------------------------------------------------
    get_after_del_resp = requests.get(f"{BASE_URL}/articles/{slug}")
    assert (
        get_after_del_resp.status_code == 200
    ), "GET after deletion should still return 200"
    assert (
        get_after_del_resp.json() == {}
    ), "GET after deletion must return an empty JSON object"
