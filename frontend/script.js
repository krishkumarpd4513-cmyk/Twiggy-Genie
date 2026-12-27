const API = "https://twiggy-genie-api-eop3.onrender.com";


// Get user ID
function getUserId() {
    const userId = document.getElementById("user-id").value;

    if (!userId) {
        alert("Please enter your User ID first!");
        return null;
    }

    return userId;
}

// Load Restaurants
async function loadRestaurants() {
    const city = document.getElementById("city").value;

    if (!city) {
        alert("Please enter your city!");
        return;
    }

    try {
        const response = await fetch(
            `${API}/restaurants?city=${encodeURIComponent(city)}`
        );

        const data = await response.json();

        const container = document.getElementById("restaurant-list");
        container.innerHTML = "";

        if (!response.ok) {
            throw new Error(data.detail || "Unable to load restaurants");
        }

        if (data.restaurants.length === 0) {
            container.innerHTML = "<p>No restaurants found.</p>";
            return;
        }

        data.restaurants.forEach(restaurant => {
            container.innerHTML += `
                <div class="card">
                    <h3>${restaurant.restaurant_name}</h3>
                    <p>📍 ${restaurant.city}</p>
                    <p>🍽️ ${restaurant.cuisine}</p>
                    <p>⭐ ${restaurant.average_rating}</p>
                    <button onclick="loadMenu('${restaurant.restaurant_id}')">
                        View Menu
                    </button>
                </div>
            `;
        });

    } catch (error) {
        alert("Error: " + error.message);
    }
}

// Load Restaurant Menu
async function loadMenu(restaurantId) {
    try {
        const response = await fetch(
            `${API}/restaurants/${restaurantId}/menu`
        );

        const data = await response.json();

        const container = document.getElementById("menu-list");
        container.innerHTML = "";

        if (!response.ok) {
            throw new Error(data.detail || "Unable to load menu");
        }

        data.menu.forEach(dish => {
            container.innerHTML += `
                <div class="card">
                    <h3>${dish.name}</h3>
                    <p>Price: ₹${dish.price}</p>
                    <p>Type: ${dish.veg_type}</p>
                    <p>⭐ ${dish.rating}</p>
                    <button onclick="addToCart('${dish.id}')">
                        Add to Cart
                    </button>
                </div>
            `;
        });

        document.getElementById("menu").scrollIntoView({
            behavior: "smooth"
        });

    } catch (error) {
        alert("Error: " + error.message);
    }
}

// Add Dish to Cart
async function addToCart(dishId) {
    const userId = getUserId();

    if (!userId) return;

    const quantity = prompt("Enter quantity:", "1");

    if (quantity === null) return;

    const parsedQuantity = Number(quantity);

    if (!Number.isInteger(parsedQuantity) || parsedQuantity <= 0) {
        alert("Enter a valid quantity!");
        return;
    }

    try {
        const response = await fetch(`${API}/cart/add`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                user_id: Number(userId),
                dish_id: dishId,
                quantity: parsedQuantity
            })
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || "Unable to add dish");
        }

        alert(data.message);
        loadCart();

    } catch (error) {
        alert("Error: " + error.message);
    }
}

// Load Cart
async function loadCart() {
    const userId = getUserId();

    if (!userId) return;

    try {
        const response = await fetch(`${API}/cart/${userId}`);
        const data = await response.json();

        const container = document.getElementById("cart-items");
        container.innerHTML = "";

        if (!response.ok) {
            throw new Error(data.detail || "Unable to load cart");
        }

        if (!data.items || data.items.length === 0) {
            container.innerHTML = "<p>Your cart is empty.</p>";
            document.getElementById("cart-total").innerText = "Total: ₹0";
            return;
        }

        data.items.forEach(item => {
            container.innerHTML += `
                <div class="card">
                    <p>${item.dish_name}</p>
                    <p>₹${item.price} × ${item.quantity}</p>
                    <p>Subtotal: ₹${item.subtotal}</p>
                </div>
            `;
        });

        document.getElementById("cart-total").innerText =
            `Total: ₹${data.total_amount}`;

    } catch (error) {
        alert("Error: " + error.message);
    }
}

// Place Order
async function placeOrder() {
    const userId = getUserId();

    if (!userId) return;

    if (!confirm("Are you sure you want to place this order?")) {
        return;
    }

    try {
        const response = await fetch(
            `${API}/orders/place/${userId}`,
            { method: "POST" }
        );

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || "Order could not be placed");
        }

        alert(
            `Order placed successfully!\nOrder ID: ${data.order_id}\nTotal: ₹${data.total_amount}`
        );

        loadCart();

    } catch (error) {
        alert("Error: " + error.message);
    }
}

// Smart Recommendations
async function loadRecommendations() {
    const userId = getUserId();
    const budget = document.getElementById("budget").value || 1000;

    if (!userId) return;

    try {
        const response = await fetch(
            `${API}/recommendations/${userId}?max_price=${budget}`
        );

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || "Unable to load recommendations");
        }

        const container = document.getElementById("recommendation-list");
        container.innerHTML = "";

        if (data.recommendations.length === 0) {
            container.innerHTML = "<p>No suitable recommendations found.</p>";
            return;
        }

        data.recommendations.forEach(restaurant => {
            container.innerHTML += `
                <div class="card">
                    <h3>${restaurant.restaurant_name}</h3>
                    <p>${restaurant.cuisine}</p>
                    <p>⭐ ${restaurant.average_rating}</p>
                    <h4>Recommended Dishes:</h4>
                    ${restaurant.recommended_dishes.map(dish => `
                        <p>${dish.dish_name} - ₹${dish.price}</p>
                    `).join("")}
                </div>
            `;
        });

    } catch (error) {
        alert("Error: " + error.message);
    }
}

// Load Order History
async function loadOrders() {
    const userId = document.getElementById("order-user-id").value;

    if (!userId) {
        alert("Please enter your User ID!");
        return;
    }

    try {
        const response = await fetch(`${API}/orders/${userId}`);
        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || "Unable to load orders");
        }

        const container = document.getElementById("order-list");
        container.innerHTML = "";

        if (data.orders.length === 0) {
            container.innerHTML = "<p>No orders found.</p>";
            return;
        }

        data.orders.forEach(order => {
            container.innerHTML += `
                <div class="card">
                    <h3>Order #${order.order_id}</h3>
                    <p>Total: ₹${order.total_amount}</p>
                    <p>Status: ${order.status}</p>
                </div>
            `;
        });

    } catch (error) {
        alert("Error: " + error.message);
    }
}

// Add View Cart Button
const cartSection = document.getElementById("cart");

const cartButton = document.createElement("button");
cartButton.innerText = "View Cart";
cartButton.onclick = loadCart;

cartSection.insertBefore(
    cartButton,
    document.getElementById("cart-items")
);