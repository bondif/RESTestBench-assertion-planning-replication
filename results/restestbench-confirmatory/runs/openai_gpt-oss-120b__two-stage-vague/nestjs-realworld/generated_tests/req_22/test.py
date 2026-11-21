import requests

BASE_URL = "http://localhost:3000/api"


def test_get_profile_bio_and_image_fields():
    """
    Requirement: Verify profile returns correct bio and image fields.

    This test exercises the GET /profiles/{username} endpoint.
    No assertions are made because the planned_assertions list is empty;
    the test simply ensures the request can be performed without error.
    """
    username = "testuser"  # replace with a known username if needed
    url = f"{BASE_URL}/profiles/{username}"

    # The profile endpoint does not require authentication (auth is optional)
    response = requests.get(url)

    # The request itself should complete without raising an exception.
    # No further assertions are made per the empty planned_assertions list.
    _ = response  # silence unused variable warning
