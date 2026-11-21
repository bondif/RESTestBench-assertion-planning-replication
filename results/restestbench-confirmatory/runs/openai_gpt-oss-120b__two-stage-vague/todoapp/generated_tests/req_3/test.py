```python
import uuid

import pytest
import requests

BASE_URL = "http://localhost:5000"


@pytest.fixture(scope="module")
def auth_token_and_todo():
    """
    Registers a new user, logs in to obtain a JWT, creates a Todo and returns
    the token together with the created Todo's details.
    """
    # ---- Register ---------------------------------------------------------
    email = f"test_user_{uuid.uuid4().hex}@example.com"
    password = "Password123!"
    register_resp = requests.post(
        f"{BASE_URL}/users/register",
        json={"email": email, "password": password},
    )
    assert register_resp.status_code == 200, "User registration failed"

    # ---- Login ------------------------------------------------------------
    login_resp = requests.post(
        f"{BASE_URL}/users/login",
        json={"email": email, "password": password},
    )
    assert login_resp.status_code == 200, "User login failed"
    token = login_resp.json()["accessToken"]
    auth_header = {"Authorization": f"Bearer {token}"}

    # ---- Create Todo ------------------------------------------------------
    todo_payload = {"title": "Test Todo", "isComplete": False}
    create_resp = requests.post(
        f"{BASE_URL}/todos",
        json=todo_payload,
        headers=auth_header,
    )
    assert create_resp.status_code == 201, "Todo creation failed"
    created_todo = create_resp.json()
    # Ensure the response contains the expected fields
    assert "id" in created_todo
    assert created_todo["title"] == todo_payload["title"]
    assert created_todo["isComplete"] == todo_payload["isComplete"]

    return {
        "token": token,
        "auth_header": auth_header,
        "todo": created_todo,
    }


def test_get_todo_by_id_success(auth_token_and_todo):
    """
    When an authenticated user creates a Todo via POST /todos and then retrieves it
    with GET /todos/{id} using the returned ID, the response status is 200 and the
    response body contains a TodoItem whose id, title, and isComplete fields exactly
    match the created Todo.
    """
    todo_id = auth_token_and_todo["todo"]["id"]
    resp = requests.get(
        f"{BASE_URL}/todos/{todo_id}",
        headers=auth_token_and_todo["auth_header"],
    )
    assert resp.status_code == 200
    fetched = resp.json()
    assert fetched["id"] == auth_token_and_todo["todo"]["id"]
    assert fetched["title"] == auth_token_and_todo["todo"]["title"]
    assert fetched["isComplete"] == auth_token_and_todo["todo"]["isComplete"]


def test_get_todo_by_id_not_found(auth_token_and_todo):
    """
    When an authenticated user requests GET /todos/{id} with an ID that does not exist
    for that user, the response status is 404.
    """
    non_existent_id = auth_token_and_todo["todo"]["id"] + 9999
    resp = requests.get(
        f"{BASE_URL}/todos/{non_existent_id}",
        headers=auth_token_and_todo["auth_header"],
    )
    assert resp.status_code == 404


def test_get_todo_by_id_unauthorized(auth_token_and_todo):
    """
    When a request to GET /todos/{id} is made without a valid Bearer token,
    the response status is 401.
