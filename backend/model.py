from sqlalchemy import (
    Column, Integer, String, Float, Boolean,
    ForeignKey, JSON
)
from sqlalchemy.orm import relationship
from backend.database import Base


# 1. Users Table
class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String)
    email = Column(String, unique=True)
    city = Column(String)
    diet = Column(String)
    allergens = Column(JSON, default=list)

    orders = relationship("Order", back_populates="user")


# 2. Restaurants Table
class Restaurant(Base):
    __tablename__ = "restaurants"

    id = Column(String, primary_key=True)
    name = Column(String)
    city = Column(String)
    cuisine = Column(String)
    description = Column(String)
    lat = Column(Float)
    lng = Column(Float)
    rating = Column(Float)
    open_hours = Column(String)
    is_open = Column(Boolean)
    price_band = Column(Integer)

    dishes = relationship("Dish", back_populates="restaurant")


# 3. Dishes Table
class Dish(Base):
    __tablename__ = "dishes"

    id = Column(String, primary_key=True)
    restaurant_id = Column(
        String, ForeignKey("restaurants.id")
    )
    name = Column(String)
    veg_type = Column(String)
    jain_friendly = Column(Boolean)
    spice_level = Column(Integer)
    allergens = Column(JSON)
    price = Column(Float)
    prep_minutes = Column(Integer)
    rating = Column(Float)

    restaurant = relationship(
        "Restaurant", back_populates="dishes"
    )


# 4. Orders Table
class Order(Base):
    __tablename__ = "orders"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    total_amount = Column(Float)
    status = Column(String, default="Pending")

    user = relationship("User", back_populates="orders")

    items = relationship(
        "OrderItem",
        back_populates="order",
        cascade="all, delete-orphan"
    )


# 5. Cart Table
class Cart(Base):
    __tablename__ = "carts"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))


# 6. Cart Items Table
class CartItem(Base):
    __tablename__ = "cart_items"

    id = Column(Integer, primary_key=True, index=True)
    cart_id = Column(Integer, ForeignKey("carts.id"))
    dish_id = Column(String, ForeignKey("dishes.id"))
    quantity = Column(Integer, default=1)

# 7. Order Items Table
class OrderItem(Base):
    __tablename__ = "order_items"

    id = Column(Integer, primary_key=True, index=True)

    order_id = Column(
        Integer,
        ForeignKey("orders.id")
    )

    dish_id = Column(
        String,
        ForeignKey("dishes.id")
    )

    quantity = Column(Integer, default=1)
    price = Column(Float)

    order = relationship("Order", back_populates="items")
    dish = relationship("Dish")

# 8. Reviews Table
class Review(Base):
    __tablename__ = "reviews"

    id = Column(Integer, primary_key=True, index=True)

    user_id = Column(
        Integer,
        ForeignKey("users.id")
    )

    restaurant_id = Column(
        String,
        ForeignKey("restaurants.id")
    )

    rating = Column(Float)
    comment = Column(String)

