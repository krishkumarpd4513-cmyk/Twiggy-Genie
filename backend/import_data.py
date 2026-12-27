import json
from pathlib import Path

from backend.database import SessionLocal
from backend import model

BASE_DIR = Path(__file__).resolve().parent.parent
DATASET_DIR = BASE_DIR / "dataset"


def load_json(filename):
    file_path = DATASET_DIR / filename

    with open(file_path, "r", encoding="utf-8") as file:
        return json.load(file)


def import_data():
    db = SessionLocal()

    try:
        # Load JSON files
        restaurants = load_json("restaurants.json")
        dishes = load_json("dishes.json")

        print("Importing restaurants...")

        for restaurant in restaurants:
            db.merge(model.Restaurant(**restaurant))

        print("Importing dishes...")

        for dish in dishes:
            db.merge(model.Dish(**dish))

        db.commit()

        print("\nDataset imported successfully!")
        print("Restaurants:", len(restaurants))
        print("Dishes:", len(dishes))

    except Exception as error:
        db.rollback()
        print("Error:", error)

    finally:
        db.close()


if __name__ == "__main__":
    import_data()