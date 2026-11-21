import pytest
import requests

BASE_URL = "http://localhost:5000"


def test_todos_endpoints_require_authentication():
    """
    Test that accessing todos endpoints without authentication returns 401 Unauthorized.
    """
    # Test GET /todos without auth
    response = requests.get(f"{BASE_URL}/todos")
    assert response.status_code == 401, f"Expected 401 for GET /todos without auth, got {response.status_code}"

    # Test POST /todos without auth
    response = requests.post(f"{BASE_URL}/todos", json={"title": "Test Todo"})
    assert response.status_code == 401, f"Expected 401 for POST /todos without auth, got {response.status_code}"

    # Test GET /todos/{id} without auth
    response = requests.get(f"{BASE_URL}/todos/1")
    assert response.status_code == 401, f"Expected 401 for GET /todos/1 without auth, got {response.status_code}"

    # Test PUT /todos/{id} without auth
    response = requests.put(f"{BASE_URL}/todos/1", json={"title": "Updated Todo"})
    assert response.status_code == 401, f"Expected 401 for PUT /todos/1 without auth, got {response.status_code}"

    # Test DELETE /todos/{id} without auth
    response = requests.delete(f"{BASE_URL}/todos/1")
    assert response.status_code == 401, f"Expected 401 for DELETE /todos/1 without auth, got {response.status_code}"
