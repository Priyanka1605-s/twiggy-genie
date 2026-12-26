
import csv
from pathlib import Path

from sqlalchemy import select, func
from sqlalchemy.dialects.postgresql import insert

from app.database import SessionLocal
from app.models import Restaurant, Dish


PROJECT_ROOT = Path(__file__).resolve().parents[3]

DATASET_DIR = (
    PROJECT_ROOT / "dataset" / "twiggy_genie_v1"
)


def parse_bool(value):
    return str(value).strip().lower() in (
        "true", "1", "yes"
    )


def parse_allergens(value):
    if not value:
        return []

    return [
        item.strip().lower()
        for item in value.split(";")
        if item.strip()
    ]


def seed_restaurants(db):
    file_path = DATASET_DIR / "restaurants.csv"

    with open(
        file_path, encoding="utf-8-sig", newline=""
    ) as file:

        reader = csv.DictReader(file)
        records = []

        for row in reader:
            records.append({
                "id": row["id"],
                "name": row["name"],
                "city": row["city"],
                "cuisine": row["cuisine"],
                "description": row["description"],
                "lat": float(row["lat"]),
                "lng": float(row["lng"]),
                "rating": float(row["rating"]),
                "open_hours": row["open_hours"],
                "is_open": parse_bool(row["is_open"]),
                "price_band": int(row["price_band"]),
            })

        if records:
            stmt = insert(Restaurant).values(records)
            stmt = stmt.on_conflict_do_nothing(
                index_elements=["id"]
            )
            db.execute(stmt)

        print(f"Restaurants processed: {len(records)}")


def seed_dishes(db):
    file_path = DATASET_DIR / "dishes.csv"

    with open(
        file_path, encoding="utf-8-sig", newline=""
    ) as file:

        reader = csv.DictReader(file)
        records = []

        for row in reader:
            records.append({
                "id": row["id"],
                "restaurant_id": row["restaurant_id"],
                "name": row["name"],
                "veg_type": row["veg_type"].strip().lower(),
                "jain_friendly": parse_bool(
                    row["jain_friendly"]
                ),
                "spice_level": int(row["spice_level"]),
                "allergens": parse_allergens(
                    row["allergens"]
                ),
                "price": int(row["price"]),
                "prep_minutes": int(row["prep_minutes"]),
                "rating": float(row["rating"]),
            })

        # Insert in batches.
        batch_size = 500

        for start in range(0, len(records), batch_size):
            batch = records[start:start + batch_size]

            stmt = insert(Dish).values(batch)
            stmt = stmt.on_conflict_do_nothing(
                index_elements=["id"]
            )
            db.execute(stmt)

        print(f"Dishes processed: {len(records)}")


def seed_database():
    print("Starting Twiggy Genie dataset import...")
    print(f"Dataset path: {DATASET_DIR}")

    db = SessionLocal()

    try:
        seed_restaurants(db)
        seed_dishes(db)

        db.commit()

        restaurant_count = db.scalar(
            select(func.count()).select_from(Restaurant)
        )

        dish_count = db.scalar(
            select(func.count()).select_from(Dish)
        )

        print("\nDatabase seeding completed!")
        print(f"Total restaurants: {restaurant_count}")
        print(f"Total dishes: {dish_count}")

    except Exception:
        db.rollback()
        print("Dataset import failed.")
        raise

    finally:
        db.close()


if __name__ == "__main__":
    seed_database()
