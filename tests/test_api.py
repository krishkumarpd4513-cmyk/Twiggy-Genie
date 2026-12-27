import pytest
from fastapi.testclient import TestClient
from backend.main import app

client = TestClient(app)


# 25 API Evaluation Test Cases

TEST_CASES = [
    # 1–2: Basic API
    ("/", "Home API"),
    ("/health", "Health Check"),

    # 3–8: Restaurant Search
    ("/restaurants?city=Mumbai", "Restaurant Search"),
    ("/restaurants?city=Mumbai&min_rating=0", "Minimum Rating"),
    ("/restaurants?city=Mumbai&sort_by_rating=true", "Rating Sorting"),
    ("/restaurants?city=Delhi", "Empty City Search"),
    ("/restaurants?city=Mumbai&min_rating=3", "Rating Filter"),
    ("/restaurants?city=Mumbai&min_rating=4", "High Rating Filter"),

    # 9–10: Restaurant Menu
    ("/restaurants/R002/menu", "Restaurant Menu"),
    ("/restaurants/INVALID/menu", "Invalid Restaurant"),

    # 11–12: User Management
    ("/users", "Get Users"),
    ("/users?user_id=1", "User Lookup"),

    # 13–14: Cart
    ("/cart/1", "View Cart"),
    ("/cart/999999", "Empty User Cart"),

    # 15–16: Orders
    ("/orders/1", "Order History"),
    ("/orders/999999", "Unknown User Orders"),

    # 17–18: Order Details
    ("/order-details/8", "Order Details"),
    ("/order-details/999999", "Invalid Order"),

    # 19–20: Reviews
    ("/reviews/R008", "Restaurant Reviews"),
    ("/reviews/INVALID", "Invalid Restaurant Reviews"),

    # 21–22: Ratings
    ("/restaurants/R008/rating", "Restaurant Rating"),
    ("/restaurants/R002/rating", "Restaurant Rating Check"),

    # 23–24: Recommendations
    ("/recommendations/1", "Smart Recommendations"),
    ("/recommendations/999999", "Unknown User Recommendations"),

    # 25: Allergen Testing
    ("/test-allergens", "Allergen Test"),
]


@pytest.mark.parametrize(
    "url,test_name",
    TEST_CASES,
    ids=[case[1] for case in TEST_CASES]
)
def test_api_evaluation(url, test_name):
    response = client.get(url)

    print(f"\n{test_name}: {response.status_code}")

    assert response.status_code < 500, (
        f"{test_name} failed with {response.status_code}"
    )