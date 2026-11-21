import requests
import pytest

BASE_URL = "http://localhost:3000/api"


def test_update_user_bio_and_image():
    # Step 1: Create a user
    create_user_payload = {
        "user": {
            "username": "updateuser1",
            "email": "updateuser1@test.com",
            "password": "pass123"
        }
    }
    create_resp = requests.post(f"{BASE_URL}/users", json=create_user_payload)
    assert create_resp.status_code == 201, f"Expected 201, got {create_resp.status_code}"
    user_data = create_resp.json()["user"]
    token = user_data["token"]

    # Step 2: PUT /api/user to update bio and image
    update_payload = {
        "user": {
            "bio": "Updated bio text",
            "image": "https://example.com/newimage.jpg"
        }
    }
    headers = {"Authorization": f"Token {token}"}
    put_resp = requests.put(f"{BASE_URL}/user", json=update_payload, headers=headers)

    # Assertion 1: PUT response status is 200
    assert put_resp.status_code == 200, f"Expected 200, got {put_resp.status_code}"

    put_data = put_resp.json()

    # Assertion 2: PUT response contains updated bio
    assert put_data.get("bio") == "Updated bio text", f"Expected bio 'Updated bio text', got {put_data.get('bio')}"

    # Assertion 3: PUT response contains updated image
    assert put_data.get("image") == "https://example.com/newimage.jpg", f"Expected image 'https://example.com/newimage.jpg', got {put_data.get('image')}"

    # Step 3: GET /api/user to verify persistence
    get_resp = requests.get(f"{BASE_URL}/user", headers=headers)
    assert get_resp.status_code == 200, f"Expected 200, got {get_resp.status_code}"
    get_data = get_resp.json()["user"]

    # Assertion 4: GET response contains updated bio
    assert get_data.get("bio") == "Updated bio text", f"Expected bio 'Updated bio text', got {get_data.get('bio')}"

    # Assertion 5: GET response contains updated image
    assert get_data.get("image") == "https://example.com/newimage.jpg", f"Expected image 'https://example.com/newimage.jpg', got {get_data.get('image')}"
