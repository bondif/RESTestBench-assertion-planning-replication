import pytest
import requests


def test_access_todos_without_authentication_returns_401():
    """
    Test that accessing todos without authentication returns 401 Unauthorized.
    
    According to the requirement, accessing the /todos endpoint without a valid
    authentication token should return a 401 Unauthorized status code.
    """
    base_url = "http://localhost:5000"
    
    # Test GET /todos without authentication
    response = requests.get(f"{base_url}/todos")
    
    # Assert that the response status code is 401 Unauthorized
    assert response.status_code == 401, f"Expected 401 Unauthorized, but got {response.status_code}"
    
    # Verify that the response does not contain a list of todos
    # The response should not be a valid JSON array of TodoItems
    try:
        data = response.json()
        # If it's JSON, it should not be a list of todos
        if isinstance(data, list):
            pytest.fail("Response should not contain a list of todos when unauthenticated")
    except ValueError:
        # If it's not valid JSON, that's acceptable for a 401 response
        pass
    
    # Test GET /todos/{id} without authentication
    response_by_id = requests.get(f"{base_url}/todos/1")
    
    # Assert that the response status code is 401 Unauthorized
    assert response_by_id.status_code == 401, f"Expected 401 Unauthorized, but got {response_by_id.status_code}"
    
    # Test POST /todos without authentication
    todo_data = {
        "title": "Test Todo",
        "isComplete": False
    }
    response_post = requests.post(f"{base_url}/todos", json=todo_data)
    
    # Assert that the response status code is 401 Unauthorized
    assert response_post.status_code == 401, f"Expected 401 Unauthorized, but got {response_post.status_code}"
    
    # Test PUT /todos/{id} without authentication
    response_put = requests.put(f"{base_url}/todos/1", json=todo_data)
    
    # Assert that the response status code is 401 Unauthorized
    assert response_put.status_code == 401, f"Expected 401 Unauthorized, but got {response_put.status_code}"
    
    # Test DELETE /todos/{id} without authentication
    response_delete = requests.delete(f"{base_url}/todos/1")
    
    # Assert that the response status code is 401 Unauthorized
    assert response_delete.status_code == 401, f"Expected 401 Unauthorized, but got {response_delete.status_code}"
