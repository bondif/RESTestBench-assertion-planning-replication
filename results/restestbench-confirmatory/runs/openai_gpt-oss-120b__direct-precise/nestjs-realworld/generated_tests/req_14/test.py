```python
import requests
import pytest

BASE_URL = "http://localhost:3000/api"


def test_update_user_profile():
    # 1. Register a new user
    register_payload = {
        "user": {
            "username": "updateuser1",
            "email": "updateuser1@test.com",
            "password": "pass123"
        }
    }
    reg_resp = requests.post(f"{BASE_URL}/users", json=register_payload)
    assert reg_resp.status_code == 201, f"Unexpected status {reg_resp.status_code} on registration"
    reg_json = reg_resp.json()
    assert isinstance(reg_json, dict), "Registration response is not a JSON object"
    assert "user" in reg_json, "Missing 'user' key in registration response"
    user_info = reg_json["user"]
    assert isinstance(user_info, dict), "'user' field is not an object"
    token = user_info.get("token")
    assert isinstance(token, str) and token, "Token missing or not a string after registration"

    # 2. Update the user's bio and image
    headers = {"Authorization": f"Token {token}"}
    update_payload = {
        "user": {
            "bio": "Updated bio text",
            "image": "https://example.com/newimage.jpg"
        }
    }
    upd_resp = requests.put(f"{BASE_URL}/user", json=update_payload, headers=headers)
    assert upd_resp.status_code == 200, f"Unexpected status {upd_resp.status_code} on update"
    upd_json = upd_resp.json()
    assert isinstance(upd_json, dict), "Update response is not a JSON object"
    # UnwrappedUserResponse fields
    for field in ("id", "username", "email", "bio", "image"):
        assert field in upd_json, f"Missing field '{field}' in update response"
    assert upd_json["bio"] == "Updated bio text", "Bio not updated correctly"
    assert upd_json["image"] == "https://example.com/newimage.jpg", "Image not updated correctly"
    assert isinstance(upd_json["bio"], str), "Bio is not a string"
    assert isinstance(upd_json["image"], str), "Image is not a string"

    # 3. Retrieve the current user and verify persistence
    get_resp = requests.get(f"{BASE_URL}/user", headers=headers)
    assert get_resp.status_code == 200, f"Unexpected status {get_resp.status_code} on get current user"
    get_json = get_resp.json()
    assert isinstance(get_json, dict), "Get user response is not a JSON object"
    assert "user" in get_json, "Missing 'user' key in get response"
    current_user = get_json["user"]
    for field in ("username", "email", "bio", "image", "token"):
        assert field in current_user, f"Missing field '{field}' in get user response"
    assert current_user["bio"] == "Updated bio text", "Persisted bio does not match expected value"
    assert current_user["image"] == "https://example.com/newimage.jpg", "Persisted image does not match expected value"
