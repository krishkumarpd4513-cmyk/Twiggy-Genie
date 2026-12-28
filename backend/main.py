import os
from pathlib import Path
from dotenv import load_dotenv
from google import genai
from backend.database import Base, engine
from backend import model
from backend.import_data import import_data
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import func
from backend.model import User, Order, Cart, CartItem, Dish, Restaurant
from fastapi import HTTPException
from pydantic import BaseModel
from fastapi import FastAPI, Depends
from sqlalchemy.orm import Session

from backend.database import get_db
from backend import model
# Load environment variables
ENV_PATH = Path(__file__).resolve().parent / ".env"
load_dotenv(ENV_PATH,override=True)
key = os.getenv("OPENAI_API_KEY", "")

print("ENV FILE:", ENV_PATH)
print("KEY LENGTH:", len(key))
print("KEY PREFIX:", key[:7])
print("KEY SUFFIX:", key[-4:])

# Initialize Gemini
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

client = genai.Client(
    api_key=GEMINI_API_KEY
) if GEMINI_API_KEY else None

# Review Request Model
class ReviewCreate(BaseModel):
    user_id: int
    restaurant_id: str
    rating: float
    comment: str

app = FastAPI(
    title="Twiggy Genie API",
    description="Food Ordering API",
    version="1.0"
)
@app.on_event("startup")
def startup_event():
    print("Creating database tables...")
    Base.metadata.create_all(bind=engine)

    print("Importing dataset...")
    import_data()

    print("Twiggy Genie database is ready!")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"]
)


@app.get("/")
def home():
    return {
        "message": "Welcome to Twiggy Genie!",
        "status": "API is running"
    }


@app.get("/health")
def health_check():
    return {"status": "healthy"}


@app.get("/restaurants")
def get_restaurants(
    city: str,
    min_rating: float = 0,
    sort_by_rating: bool = False,
    db: Session = Depends(get_db)
):

    restaurants = db.query(model.Restaurant).filter(
        model.Restaurant.city.ilike(city)
    ).all()
    
    result = []

    for restaurant in restaurants:
        if not restaurant.is_open:
            continue
        
        # Calculate average rating
        avg_rating = db.query(
            func.avg(model.Review.rating)
        ).filter(
            model.Review.restaurant_id == restaurant.id
        ).scalar()

        avg_rating = float(avg_rating) if avg_rating is not None else 0.0

        # Minimum rating filter
        if avg_rating < min_rating:
            continue

        result.append({
            "restaurant_id": restaurant.id,
            "restaurant_name": restaurant.name,
            "city": restaurant.city,
            "cuisine": restaurant.cuisine,
            "is_open": restaurant.is_open,
            "average_rating": round(avg_rating, 2)
        })

    # Sort by highest rating
    if sort_by_rating:
        result.sort(
            key=lambda x: x["average_rating"],
            reverse=True
        )

    return {
        "total_restaurants": len(result),
        "restaurants": result
    }

@app.get("/restaurants/{restaurant_id}/menu")
def get_menu(restaurant_id: str, db: Session = Depends(get_db)):

    restaurant = db.query(model.Restaurant).filter(
        model.Restaurant.id == restaurant_id
    ).first()

    if not restaurant:
        return {"error": "Restaurant not found"}

    dishes = db.query(model.Dish).filter(
        model.Dish.restaurant_id == restaurant_id
    ).all()

    return {
        "restaurant": restaurant.name,
        "restaurant_id": restaurant.id,
        "total_dishes": len(dishes),
        "menu": [
            {
                "id": dish.id,
                "name": dish.name,
                "veg_type": dish.veg_type,
                "price": dish.price,
                "rating": dish.rating,
                "spice_level": dish.spice_level,
                "allergens":dish.allergens
            }
            for dish in dishes
        ]
    }
class CartRequest(BaseModel):
    user_id: int
    dish_id: str
    quantity: int = 1


@app.post("/cart/add")
def add_to_cart(data: CartRequest, db: Session = Depends(get_db)):
    if data.quantity <= 0:
        raise HTTPException(
            status_code=400,
            detail="Quantity must be greater than zero"
        )
    # Check user
    user = db.query(model.User).filter(
        model.User.id == data.user_id
    ).first()

    if not user:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    # Check dish
    dish = db.query(model.Dish).filter(
        model.Dish.id == data.dish_id
    ).first()

    if not dish:
        raise HTTPException(
            status_code=404,
            detail="Dish not found"
        )
    # Check restaurant status
    restaurant = db.query(model.Restaurant).filter(
       model.Restaurant.id == dish.restaurant_id
    ).first()

    if not restaurant:
        raise HTTPException(
            status_code=404,
            detail="Restaurant not found"
        )

    if not restaurant.is_open:
        raise HTTPException(
            status_code=400,
            detail="Restaurant is currently closed"
        )

    # Find user's cart
    cart = db.query(model.Cart).filter(
        model.Cart.user_id == data.user_id
    ).first()

    # Create cart if not available
    if not cart:
        cart = model.Cart(user_id=data.user_id)
        db.add(cart)
        db.commit()
        db.refresh(cart)

    # Add dish to cart
    cart_item = db.query(model.CartItem).filter(
        model.CartItem.cart_id == cart.id,
        model.CartItem.dish_id == data.dish_id
    ).first()

    if cart_item:
        if cart_item.quantity + data.quantity >10:
            raise HTTPException(
                status_code=400,
                detail="Maximum 10 quantity allowed per dish"
            )

        cart_item.quantity += data.quantity

    else:
         if data.quantity > 10:
             raise HTTPException(
                 status_code=400,
                 detail="Maximum 10 quantity allowed per dish"
            )
         cart_item = model.CartItem(
            cart_id=cart.id,
            dish_id=data.dish_id,
            quantity=data.quantity
         )
         db.add(cart_item)

    db.commit()

    return {
        "message": "Dish added to cart successfully",
        "dish": dish.name,
        "quantity": data.quantity
    }

class UserCreate(BaseModel):
    name: str
    email: str
    city: str
    diet: str
    allergens: list = []


@app.post("/users")
def create_user(data: UserCreate, db: Session = Depends(get_db)):

    existing_user = db.query(model.User).filter(
        model.User.email == data.email
    ).first()

    if existing_user:
        raise HTTPException(
            status_code=400,
            detail="Email already registered"
        )

    user = model.User(
        name=data.name,
        email=data.email,
        city=data.city,
        diet=data.diet,
        allergens=data.allergens
    )

    db.add(user)
    db.commit()
    db.refresh(user)

    return {
        "message": "User created successfully",
        "user_id": user.id,
        "name": user.name,
        "email": user.email
    }

@app.get("/users")
def get_users(db: Session = Depends(get_db)):

    users = db.query(model.User).all()

    return [
        {
            "id": user.id,
            "name": user.name,
            "email": user.email,
            "city": user.city,
            "diet": user.diet,
            "allergens": user.allergens
        }
        for user in users
    ]
@app.get("/cart/{user_id}")
def view_cart(user_id: int, db: Session = Depends(get_db)):

    cart = db.query(model.Cart).filter(
        model.Cart.user_id == user_id
    ).first()

    if not cart:
        return {"message": "Cart is empty"}

    cart_items = db.query(model.CartItem).filter(
        model.CartItem.cart_id == cart.id
    ).all()

    items = []
    total = 0

    for item in cart_items:

        dish = db.query(model.Dish).filter(
            model.Dish.id == item.dish_id
        ).first()

        subtotal = dish.price * item.quantity
        total += subtotal

        items.append({
            "dish_id": dish.id,
            "dish_name": dish.name,
            "price": dish.price,
            "quantity": item.quantity,
            "subtotal": subtotal
        })

    return {
        "user_id": user_id,
        "items": items,
        "total_amount": total
    }
@app.post("/orders/place/{user_id}")
def place_order(user_id: int, db: Session = Depends(get_db)):

    # Find user
    user = db.query(model.User).filter(
        model.User.id == user_id
    ).first()

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    # Find cart
    cart = db.query(model.Cart).filter(
        model.Cart.user_id == user_id
    ).first()

    if not cart:
        raise HTTPException(status_code=404, detail="Cart not found")

    # Find cart items
    items = db.query(model.CartItem).filter(
        model.CartItem.cart_id == cart.id
    ).all()

    if not items:
        raise HTTPException(status_code=400, detail="Cart is empty")

    total = 0

    for item in items:
        dish = db.query(model.Dish).filter(
            model.Dish.id == item.dish_id
        ).first()

        restaurant = db.query(model.Restaurant).filter(
            model.Restaurant.id == dish.restaurant_id
        ).first()

        if not restaurant.is_open:
            raise HTTPException(
                status_code=400,
                detail=f"{restaurant.name} is currently closed"
            )

        total += dish.price * item.quantity

        # Create order
    order = model.Order(
        user_id=user_id,
        total_amount=total,
        status="Confirmed"
    )

    db.add(order)
    db.flush()

    # Save each dish in OrderItem table
    for item in items:

        dish = db.query(model.Dish).filter(
            model.Dish.id == item.dish_id
        ).first()

        order_item = model.OrderItem(
            order_id=order.id,
            dish_id=item.dish_id,
            quantity=item.quantity,
            price=dish.price
        )

        db.add(order_item)

        # Remove item from cart
        db.delete(item)

    db.commit()
    db.refresh(order)

    return {
        "message": "Order placed successfully",
        "order_id": order.id,
        "user_id": user_id,
        "total_amount": total,
        "status": order.status
    }

@app.get("/orders/{user_id}")
def get_order_history(user_id: int, db: Session = Depends(get_db)):

    user = db.query(User).filter(User.id == user_id).first()

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    orders = db.query(Order).filter(
        Order.user_id == user_id
    ).all()

    return {
        "user_id": user_id,
        "total_orders": len(orders),
        "orders": [
            {
                "order_id": order.id,
                "total_amount": order.total_amount,
                "status": order.status,
                "items":[
                    {
                        "dish_id": item.dish_id,
                        "dish_name": item.dish.name if item.dish else "Unknown Dish",
                        "quantity": item.quantity,
                        "price": item.price
                    }
                    for item in order.items
                ]
            }
            for order in orders
        ]
    }

# Order Details API
@app.get("/order-details/{order_id}")
def get_order_details(order_id: int, db: Session = Depends(get_db)):

    # Find order
    order = db.query(model.Order).filter(
        model.Order.id == order_id
    ).first()

    if not order:
        raise HTTPException(status_code=404, detail="Order not found")

    # Find order items
    order_items = db.query(model.OrderItem).filter(
        model.OrderItem.order_id == order_id
    ).all()

    items = []

    for item in order_items:

        dish = db.query(model.Dish).filter(
            model.Dish.id == item.dish_id
        ).first()

        items.append({
            "dish_id": item.dish_id,
            "dish_name": dish.name if dish else "Unknown Dish",
            "price": item.price,
            "quantity": item.quantity,
            "subtotal": item.price * item.quantity
        })

    return {
        "order_id": order.id,
        "user_id": order.user_id,
        "items": items,
        "total_amount": order.total_amount,
        "status": order.status
    }

# Cancel Order API
@app.put("/orders/cancel/{order_id}")
def cancel_order(order_id: int, db: Session = Depends(get_db)):

    # Find order
    order = db.query(model.Order).filter(
        model.Order.id == order_id
    ).first()

    # Check if order exists
    if not order:
        raise HTTPException(
            status_code=404,
            detail="Order not found"
        )

    # Check if already cancelled
    if order.status == "Cancelled":
        raise HTTPException(
            status_code=400,
            detail="Order is already cancelled"
        )

    # Update order status
    order.status = "Cancelled"

    db.commit()
    db.refresh(order)

    return {
        "message": "Order cancelled successfully",
        "order_id": order.id,
        "status": order.status
    }

# Update Order Status API
@app.put("/orders/status/{order_id}")
def update_order_status(
    order_id: int,
    new_status: str,
    db: Session = Depends(get_db)
):

    # Find order
    order = db.query(model.Order).filter(
        model.Order.id == order_id
    ).first()

    if not order:
        raise HTTPException(
            status_code=404,
            detail="Order not found"
        )

    # Allowed statuses
    allowed_statuses = [
        "Confirmed",
        "Preparing",
        "Out for Delivery",
        "Delivered",
        "Cancelled"
    ]

    if new_status not in allowed_statuses:
        raise HTTPException(
            status_code=400,
            detail="Invalid order status"
        )

    if order.status == "Cancelled":
        raise HTTPException(
            status_code=400,
            detail="Cancelled order cannot be updated"
        )

    # Update status
    order.status = new_status

    db.commit()
    db.refresh(order)

    return {
        "message": "Order status updated successfully",
        "order_id": order.id,
        "new_status": order.status
    }

# Create Restaurant Review API
@app.post("/reviews")
def create_review(
    review: ReviewCreate,
    db: Session = Depends(get_db)
):

    # Check user exists
    user = db.query(model.User).filter(
        model.User.id == review.user_id
    ).first()

    if not user:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    # Check restaurant exists
    restaurant = db.query(model.Restaurant).filter(
        model.Restaurant.id == review.restaurant_id
    ).first()

    if not restaurant:
        raise HTTPException(
            status_code=404,
            detail="Restaurant not found"
        )
    # Check duplicate review
    existing_review = db.query(model.Review).filter(
       model.Review.user_id == review.user_id,
       model.Review.restaurant_id == review.restaurant_id
    ).first()

    if existing_review:
        raise HTTPException(
            status_code=400,
            detail="You have already reviewed this restaurant"
        )

    # Validate rating
    if review.rating < 1 or review.rating > 5:
        raise HTTPException(
            status_code=400,
            detail="Rating must be between 1 and 5"
        )

    # Create review
    new_review = model.Review(
        user_id=review.user_id,
        restaurant_id=review.restaurant_id,
        rating=review.rating,
        comment=review.comment
    )

    db.add(new_review)
    db.commit()
    db.refresh(new_review)

    return {
        "message": "Review submitted successfully",
        "review_id": new_review.id,
        "user_id": new_review.user_id,
        "restaurant_id": new_review.restaurant_id,
        "rating": new_review.rating,
        "comment": new_review.comment
    }

# Get Restaurant Reviews API
@app.get("/reviews/{restaurant_id}")
def get_restaurant_reviews(
    restaurant_id: str,
    db: Session = Depends(get_db)
):

    # Check restaurant exists
    restaurant = db.query(model.Restaurant).filter(
        model.Restaurant.id == restaurant_id
    ).first()

    if not restaurant:
        raise HTTPException(
            status_code=404,
            detail="Restaurant not found"
        )

    # Get all reviews
    reviews = db.query(model.Review).filter(
        model.Review.restaurant_id == restaurant_id
    ).all()

    return {
        "restaurant_id": restaurant_id,
        "restaurant_name": restaurant.name,
        "total_reviews": len(reviews),
        "reviews": [
            {
                "review_id": review.id,
                "user_id": review.user_id,
                "rating": review.rating,
                "comment": review.comment
            }
            for review in reviews
        ]
    }

# Restaurant Average Rating API
@app.get("/restaurants/{restaurant_id}/rating")
def get_restaurant_rating(
    restaurant_id: str,
    db: Session = Depends(get_db)
):

    # Check restaurant exists
    restaurant = db.query(model.Restaurant).filter(
        model.Restaurant.id == restaurant_id
    ).first()

    if not restaurant:
        raise HTTPException(
            status_code=404,
            detail="Restaurant not found"
        )

    # Get all reviews
    reviews = db.query(model.Review).filter(
        model.Review.restaurant_id == restaurant_id
    ).all()

    # Check if reviews exist
    if not reviews:
        return {
            "restaurant_id": restaurant_id,
            "restaurant_name": restaurant.name,
            "total_reviews": 0,
            "average_rating": 0
        }

    # Calculate average rating
    average_rating = sum(
        review.rating for review in reviews
    ) / len(reviews)

    return {
        "restaurant_id": restaurant_id,
        "restaurant_name": restaurant.name,
        "total_reviews": len(reviews),
        "average_rating": float(f"{average_rating:.2f}")
    }

# Smart Restaurant Recommendation API
@app.get("/recommendations/{user_id}")
def recommend_restaurants(
    user_id: int,
    max_price: float = 1000,
    db: Session = Depends(get_db)
):

    # Find user
    user = db.query(model.User).filter(
        model.User.id == user_id
    ).first()

    if not user:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )
    if max_price <= 0:
        raise HTTPException(
            status_code=400,
            detail="Budget must be greater than zero"
    )

    # Find restaurants in user's city
    restaurants = db.query(model.Restaurant).filter(
        model.Restaurant.city.ilike(user.city)
    ).all()

    recommendations = []

    for restaurant in restaurants:

        # Skip closed restaurants
        if not restaurant.is_open:
            continue

        # Find dishes of restaurant
        dishes = db.query(model.Dish).filter(
            model.Dish.restaurant_id == restaurant.id
        ).all()

        suitable_dishes = []
        seen_dishes = set()

        for dish in dishes:
            if dish.price > max_price:
                continue

            # Check diet preference
            if user.diet.lower() == "veg" and dish.veg_type.lower() != "veg":
                continue

            if user.diet.lower() == "non-veg" and dish.veg_type.lower() != "non-veg":
                continue

            # Check allergens
            user_allergens = {
                a.strip().lower().rstrip("s")
                for a in (user.allergens or [])
            }

            dish_allergens = {
                a.strip().lower().rstrip("s")
                for a in (dish.allergens or [])
            }

            if user_allergens.intersection(dish_allergens):
                continue

            # Remove duplicate dish names
            dish_name = dish.name.strip().lower()

            if dish_name in seen_dishes:
                continue

            seen_dishes.add(dish_name)

            suitable_dishes.append({
                "dish_id": dish.id,
                "dish_name": dish.name,
                "price": dish.price,
                "veg_type": dish.veg_type
            })

        if suitable_dishes:

            # Calculate average restaurant rating
            avg_rating = db.query(
                func.avg(model.Review.rating)
            ).filter(
                model.Review.restaurant_id == restaurant.id
            ).scalar()

            avg_rating = float(avg_rating) if avg_rating else 0.0

            recommendations.append({
                "restaurant_id": restaurant.id,
                "restaurant_name": restaurant.name,
                "cuisine": restaurant.cuisine,
                "average_rating": round(avg_rating, 2),
                "recommended_dishes": suitable_dishes
            })

    # Sort by highest rating
    recommendations.sort(
        key=lambda x: x["average_rating"],
        reverse=True
    )

    return {
        "user_id": user.id,
        "user_city": user.city,
        "diet_preference": user.diet,
        "total_recommendations": len(recommendations),
        "recommendations": recommendations
    }

@app.put("/users/{user_id}/allergens")
def update_user_allergens(
    user_id: int,
    allergens: list[str],
    db: Session = Depends(get_db)
):
    user = db.query(model.User).filter(
        model.User.id == user_id
    ).first()

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    user.allergens = allergens

    db.commit()
    db.refresh(user)

    return {
        "message": "Allergens updated successfully",
        "user_id": user.id,
        "allergens": user.allergens
    }

@app.get("/test-allergens")
def test_allergens(db: Session = Depends(get_db)):

    dishes = db.query(model.Dish).all()

    return [
        {
            "dish_id": dish.id,
            "dish_name": dish.name,
            "allergens": dish.allergens
        }
        for dish in dishes
        if dish.allergens
    ]

@app.put("/restaurants/{restaurant_id}/status")
def update_restaurant_status(
    restaurant_id: str,
    is_open: bool,
    db: Session = Depends(get_db)
):
    restaurant = db.query(model.Restaurant).filter(
        model.Restaurant.id == restaurant_id
    ).first()

    if not restaurant:
        raise HTTPException(
            status_code=404,
            detail="Restaurant not found"
        )

    restaurant.is_open = is_open

    db.commit()
    db.refresh(restaurant)

    return {
        "message": "Restaurant status updated successfully",
        "restaurant_id": restaurant.id,
        "is_open": restaurant.is_open
    }

# =====================================
# OPENAI GENIE CHATBOT API
# =====================================

class ChatRequest(BaseModel):
    message: str

# =====================================
# GEMINI GENIE CHATBOT API
# =====================================

@app.post("/ai-chat")
def ai_chat(data: ChatRequest):

    if not client:
        raise HTTPException(
            status_code=500,
            detail="Gemini API key is not configured"
        )

    if not data.message.strip():
        raise HTTPException(
            status_code=400,
            detail="Message cannot be empty"
        )

    try:
        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=data.message,
            config={
                "system_instruction": """
                You are Twiggy Genie, a friendly food ordering assistant.

                Help users:
                1. Discover food.
                2. Find budget-friendly meals.
                3. Understand vegetarian and non-vegetarian options.
                4. Choose restaurants.
                5. Answer food-related questions.

                Keep answers simple and friendly.

                Never invent restaurant availability,
                menu items or prices.
                """
            }
        )

        return {
            "success": True,
            "reply": response.text
        }

    except Exception as error:

        print("GEMINI ERROR:", repr(error), flush=True)

        raise HTTPException(
            status_code=502,
            detail="Unable to get response from Gemini"
        )
