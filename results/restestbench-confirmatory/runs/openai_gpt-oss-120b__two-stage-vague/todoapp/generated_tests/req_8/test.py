import uuid

import pytest
import requests

BASE_URL = "http://localhost:5000"


def register_user(email: str, password: str) -> requests.Response:
    return requests.post(
        f"{BASE_URL}/users/register",
        json={"email": email, "password": password},
    )


def login_user(email: str, password: str) -> str:
    resp = requests.post(
        f"{BASE_URL}/users/login",
        json={"email": email, "password": password},
    )
    resp.raise_for_status()
    data = resp.json()
    # Structural precondition: token must be present
    assert "accessToken" in data
    return data["accessToken"]


def create_todo(token: str, title: str) -> dict:
    resp = requests.post(
        f"{BASE_URL}/todos",
        json={"title": title},
        headers={"Authorization": f"Bearer {token}"},
    )
    resp.raise_for_status()
    todo = resp.json()
    # Structural precondition: created todo must have an id
    assert "id" in todo
    return todo


def delete_todo(token: str, todo_id: int) -> requests.Response:
    return requests.delete(
        f"{BASE_URL}/todos/{todo_id}",
        headers={"Authorization": f"Bearer {token}"},
    )


def get_todo(token: str, todo_id: int) -> requests.Response:
    return requests.get(
        f"{BASE_URL}/todos/{todo_id}",
        headers={"Authorization": f"Bearer {token}"},
    )


@pytest.fixture(scope="module")
def user_a_credentials():
    email = f"user_a_{uuid.uuid4()}@example.com"
    password = "Password123!"
    reg_resp = register_user(email, password)
    assert reg_resp.status_code == 200
    token = login_user(email, password)
    return {"email": email, "password": password, "token": token}


@pytest.fixture(scope="module")
def user_b_credentials():
    email = f"user_b_{uuid.uuid4()}@example.com"
    password = "Password123!"
    reg_resp = register_user(email, password)
    assert reg_resp.status_code == 200
    token = login_user(email, password)
    return {"email": email, "password": password, "token": token}


def test_user_cannot_delete_another_users_todo(user_a_credentials, user_b_credentials):
    # User B creates a todo
    todo = create_todo(user_b_credentials["token"], title="User B's secret todo")
    todo_id = todo["id"]

    # User A attempts to delete User B's todo
    delete_resp = delete_todo(user_a_credentials["token"], todo_id)
    # Assertion 1: deletion attempt returns 404
    assert delete_resp.status_code == 404

    # Verify the todo still exists for User B
    get_resp = get_todo(user_b_credentials["token"], todo_id)
    # Assertion 2: GET after failed delete returns 200
    assert get_resp.status_code == 200
    fetched_todo = get_resp.json()
    # Structural check: fetched todo has the same id
    assert fetched_todo.get("id") == todo_id
