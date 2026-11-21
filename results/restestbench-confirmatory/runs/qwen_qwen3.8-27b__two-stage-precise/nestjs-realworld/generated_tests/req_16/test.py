import requests
import pytest

BASE_URL = "http://localhost:3000/api"


def test_follow_status_lookup():
    # Create user1
    user1_payload = {
        "user": {
            "username": "profileviewer1",
            "email": "profileviewer1@test.com",
            "password": "pass123"
        }
    }
    resp = requests.post(f"{BASE_URL}/users", json=user1_payload)
    assert resp.status_code == 201
    user1_data = resp.json()["user"]
    user1_token = user1_data["token"]
    user1_headers = {"Authorization": f"Token {user1_token}"}

    # Create user2
    user2_payload = {
        "user": {
            "username": "profiletarget1",
            "email": "profiletarget1@test.com",
            "password": "pass123"
        }
    }
    resp = requests.post(f"{BASE_URL}/users", json=user2_payload)
    assert resp.status_code == 201

    # GET profile before follow
    resp = requests.get(f"{BASE_URL}/profiles/profiletarget1", headers=user1_headers)
    assert resp.status_code == 200
    profile = resp.json()["profile"]
    assert profile["following"] is False

    # Follow user2
    resp = requests.post(f"{BASE_URL}/profiles/profiletarget1/follow", headers=user1_headers)
    assert resp.status_code in [200, 201]

    # GET profile after follow
    resp = requests.get(f"{BASE_URL}/profiles/profiletarget1", headers=user1_headers)
    assert resp.status_code == 200
    profile = resp.json()["profile"]
    assert profile["following"] is True
    assert profile["username"] == "profiletarget1"

    # Unfollow user2
    resp = requests.delete(f"{BASE_URL}/profiles/profiletarget1/follow", headers=user1_headers)
    assert resp.status_code == 200

    # GET profile after unfollow
    resp = requests.get(f"{BASE_URL}/profiles/profiletarget1", headers=user1_headers)
    assert resp.status_code == 200
    profile = resp.json()["profile"]
    assert profile["following"] is False
