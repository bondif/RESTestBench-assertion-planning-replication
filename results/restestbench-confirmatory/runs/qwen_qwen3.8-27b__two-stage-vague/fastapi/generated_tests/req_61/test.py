import pytest
import requests


def test_signup_rejects_null_email():
    url = "http://localhost:8000/api/v1/users/signup"
    payload = {
        "email": None,
        "password": "validpassword123",
        "full_name": "Test User"
    }
    
    response = requests.post(url, json=payload)
    
    # Assert 422 status code
    assert response.status_code == 422
    
    # Parse response body
    body = response.json()
    
    # Assert 'detail' array exists and has at least one validation error
    assert "detail" in body
    assert isinstance(body["detail"], list)
    assert len(body["detail"]) >= 1
    
    # Assert at least one validation error has 'loc' containing 'email'
    found_email_error = False
    for error in body["detail"]:
        if "loc" in error:
            loc = error["loc"]
            # Check if 'email' is in the loc array
            if "email" in loc:
                found_email_error = True
                break
    
    assert found_email_error, "No validation error found with 'email' in 'loc'"
