from database import SessionLocal
import model

db = SessionLocal()

try:
    restaurant_count = db.query(model.Restaurant).count()
    dish_count = db.query(model.Dish).count()

    print("===== DATABASE VERIFICATION =====")
    print("Total Restaurants:", restaurant_count)
    print("Total Dishes:", dish_count)

    print("\nFirst 5 Restaurants:")
    restaurants = db.query(model.Restaurant).limit(5).all()

    for restaurant in restaurants:
        print(restaurant.id, "-", restaurant.name)

finally:
    db.close()