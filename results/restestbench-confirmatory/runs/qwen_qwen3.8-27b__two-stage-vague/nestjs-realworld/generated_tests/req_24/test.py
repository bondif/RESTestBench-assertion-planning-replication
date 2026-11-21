import pytest
import requests
from datetime import datetime


def test_articles_sorted_descending_by_created_date():
    """
    Verify articles are returned in descending order by created date.
    """
    base_url = "http://localhost:3000/api"
    
    # Register a new user to get a token (though GET /articles doesn't require auth, 
    # we might need it for other operations or just to ensure we have a valid session if needed)
    # However, the requirement is just to check the order of GET /articles.
    # Let's just call GET /articles directly.
    
    response = requests.get(f"{base_url}/articles")
    
    # Structural precondition: The request should be successful
    assert response.status_code == 200, f"Expected status code 200, got {response.status_code}"
    
    data = response.json()
    
    # Structural precondition: The response should contain an 'articles' list
    assert "articles" in data, "Response does not contain 'articles' key"
    articles = data["articles"]
    
    # If there are fewer than 2 articles, we can't really verify sorting order meaningfully,
    # but the assertion is about the order. If 0 or 1, it's trivially sorted.
    # We will check the order for all returned articles.
    
    # Extract created dates
    created_dates = []
    for article in articles:
        assert "created" in article, f"Article missing 'created' field: {article}"
        # Parse the date-time string
        # The format is typically ISO 8601, e.g., "2023-10-27T10:00:00.000Z"
        # Python's fromisoformat in 3.7+ handles most ISO formats, but 'Z' suffix needs handling in older versions.
        # Let's replace 'Z' with '+00:00' for compatibility.
        created_str = article["created"].replace('Z', '+00:00')
        created_date = datetime.fromisoformat(created_str)
        created_dates.append(created_date)
    
    # Verify descending order
    for i in range(len(created_dates) - 1):
        assert created_dates[i] >= created_dates[i + 1], \
            f"Articles not in descending order by created date. " \
            f"Article {i} created at {created_dates[i]} is earlier than Article {i+1} created at {created_dates[i+1]}"
