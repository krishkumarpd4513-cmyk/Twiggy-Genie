from fastmcp import FastMCP
import requests

# Initialize MCP Server
mcp = FastMCP("Twiggy Genie")

# Backend API URL
API = "http://127.0.0.1:8000"


# 1. Search Restaurants
@mcp.tool()
def search_restaurants(city: str):
    """Search restaurants in a city."""

    response = requests.get(
        f"{API}/restaurants",
        params={"city": city}
    )

    return response.json()


# 2. Get Restaurant Menu
@mcp.tool()
def get_menu(restaurant_id: str):
    """Get the menu of a restaurant."""

    response = requests.get(
        f"{API}/restaurants/{restaurant_id}/menu"
    )

    return response.json()


# 3. Add To Cart
@mcp.tool()
def add_to_cart(user_id: int, dish_id: str, quantity: int = 1):
    """Add a dish to the shopping cart."""

    response = requests.post(
        f"{API}/cart/add",
        json={
            "user_id": user_id,
            "dish_id": dish_id,
            "quantity": quantity
        }
    )

    return response.json()


# 4. View Cart
@mcp.tool()
def view_cart(user_id: int):
    """View the user's shopping cart."""

    response = requests.get(
        f"{API}/cart/{user_id}"
    )

    return response.json()


# 5. Preview Order
@mcp.tool()
def preview_order(user_id: int):
    """Preview cart contents before placing an order."""

    response = requests.get(
        f"{API}/cart/{user_id}"
    )

    return response.json()


# 6. Place Order
@mcp.tool()
def place_order(user_id: int, confirm: bool = False):
    """Place an order only after user confirmation."""

    if not confirm:
        return {
            "message": "Please confirm the order before placing it."
        }

    response = requests.post(
        f"{API}/orders/place/{user_id}"
    )

    return response.json()


# 7. Track Order
@mcp.tool()
def track_order(order_id: int):
    """Track order details and status."""

    response = requests.get(
        f"{API}/order-details/{order_id}"
    )

    return response.json()


# 8. Cancel Order
@mcp.tool()
def cancel_order(order_id: int):
    """Cancel an order."""

    response = requests.put(
        f"{API}/orders/cancel/{order_id}"
    )

    return response.json()


# Run MCP Server
if __name__ == "__main__":

    mcp.run(
        transport="http",
        host="0.0.0.0",
        port=8001
    )