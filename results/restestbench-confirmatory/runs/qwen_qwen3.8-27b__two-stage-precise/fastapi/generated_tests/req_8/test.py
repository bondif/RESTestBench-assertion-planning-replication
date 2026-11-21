import uuid
import requests
import pytest

BASE_URL = "http://localhost:8000"


def test_update_item_with_second_user_token_fails():
    # Generate unique emails for the two users
    unique_id = str(uuid.uuid4())
    email1 = f"user1_{unique_id}@example.com"
    email2 = f"user2_{unique_id}@example.com"
    password = "password123"

    # 1. Register first normal user
    resp1 = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json={
            "email": email1,
            "password": password,
            "full_name": "User One"
        }
    )
    assert resp1.status_code == 200, f"Expected 200 for first user signup, got {resp1.status_code}: {resp1.text}"
    user1_data = resp1.json()
    assert "id" in user1_data, "First user signup response missing 'id'"

    # 2. Login first user to get access token
    resp2 = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={
            "username": email1,
            "password": password
        }
    )
    assert resp2.status_code == 200, f"Expected 200 for first user login, got {resp2.status_code}: {resp2.text}"
    token1_data = resp2.json()
    assert "access_token" in token1_data, "First user login response missing 'access_token'"
    token1 = token1_data["access_token"]

    # 3. Create an item using first user's token
    item_title = f"Item {unique_id}"
    resp3 = requests.post(
        f"{BASE_URL}/api/v1/items/",
        json={
            "title": item_title,
            "description": "Test item"
        },
        headers={
            "Authorization": f"Bearer {token1}"
        }
    )
    assert resp3.status_code == 200, f"Expected 200 for item creation, got {resp3.status_code}: {resp3.text}"
    item_data = resp3.json()
    assert "id" in item_data, "Item creation response missing 'id'"
    item_id = item_data["id"]

    # 4. Register second normal user
    resp4 = requests.post(
        f"{BASE_URL}/api/v1/users/signup",
        json={
            "email": email2,
            "password": password,
            "full_name": "User Two"
        }
    )
    assert resp4.status_code == 200, f"Expected 200 for second user signup, got {resp4.status_code}: {resp4.text}"
    user2_data = resp4.json()
    assert "id" in user2_data, "Second user signup response missing 'id'"

    # 5. Login second user to get access token
    resp5 = requests.post(
        f"{BASE_URL}/api/v1/login/access-token",
        data={
            "username": email2,
            "password": password
        }
    )
    assert resp5.status_code == 200, f"Expected 200 for second user login, got {resp5.status_code}: {resp5.text}"
    token2_data = resp5.json()
    assert "access_token" in token2_data, "Second user login response missing 'access_token'"
    token2 = token2_data["access_token"]

    # 6. Attempt to update the first user's item using the second user's token
    resp6 = requests.put(
        f"{BASE_URL}/api/v1/items/{item_id}",
        json={
            "title": "Updated Item",
            "description": "Updated description"
        },
        headers={
            "Authorization": f"Bearer {token2}"
        }
    )
    assert resp6.status_code == 400, f"Expected 400 for unauthorized item update, got {resp6.status_code}: {resp6.text}"
    
    # 7. Verify the response body contains 'Not enough permissions' in the detail field
    body = resp6.json()
    assert "detail" in body, "Response body missing 'detail' field"
    assert body["detail"] == "Not enough permissions", f"Expected detail to be 'Not enough permissions', got {body['detail']}"
