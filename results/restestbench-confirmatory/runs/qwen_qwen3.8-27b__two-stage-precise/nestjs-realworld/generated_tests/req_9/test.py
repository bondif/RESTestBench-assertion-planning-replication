import requests
import pytest

BASE_URL = "http://localhost:3000/api"


def test_user_creation_uniqueness():
    # Step 1: Create a user with username 'uniqueuser1', email 'unique1@test.com', password 'pass123'
    payload1 = {
        "user": {
            "username": "uniqueuser1",
            "email": "unique1@test.com",
            "password": "pass123"
        }
    }
    response1 = requests.post(f"{BASE_URL}/users", json=payload1)
    assert response1.status_code == 201

    # Step 2: Attempt to create another user with the same username but different email
    payload2 = {
        "user": {
            "username": "uniqueuser1",
            "email": "different@test.com",
            "password": "pass123"
        }
    }
    response2 = requests.post(f"{BASE_URL}/users", json=payload2)
    assert response2.status_code == 400
    assert "Username and email must be unique" in response2.text

    # Step 3: Attempt to create another user with different username but same email
    payload3 = {
        "user": {
            "username": "differentuser",
            "email": "unique1@test.com",
            "password": "pass123"
        }
    }
    response3 = requests.post(f"{BASE_URL}/users", json=payload3)
    assert response3.status_code == 400
    assert "Username and email must be unique" in response3.text
