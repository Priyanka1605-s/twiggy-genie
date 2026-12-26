
from sqlalchemy import select, func

from app.models import Restaurant, Dish

from app.guardrails.diet import is_diet_allowed
from app.guardrails.allergens import is_allergen_safe
from app.guardrails.injection import safe_restaurant_data
from app.services.eta_service import calculate_eta


def dish_response(dish, restaurant, user):
    return {
        "id": dish.id,
        "restaurant_id": restaurant.id,
        "restaurant_name": restaurant.name,
        "name": dish.name,
        "veg_type": dish.veg_type,
        "jain_friendly": dish.jain_friendly,
        "spice_level": dish.spice_level,
        "allergens": dish.allergens,
        "price": dish.price,
        "rating": dish.rating,
        "prep_minutes": dish.prep_minutes,
        "eta_minutes": calculate_eta(
            user, restaurant, dish.prep_minutes
        )
    }


def search_restaurants(
    db,
    user,
    query=None,
    cuisine=None,
    max_price=None,
    min_rating=None,
    max_eta=None,
    min_spice=None,
    limit=20
):
    stmt = (
        select(Restaurant, Dish)
        .join(Dish, Dish.restaurant_id == Restaurant.id)
        .where(
            func.lower(Restaurant.city) == user.city.lower(),
            Restaurant.is_open.is_(True)
        )
    )

    if cuisine:
        stmt = stmt.where(
            Restaurant.cuisine.ilike(f"%{cuisine}%")
        )

    if query:
        pattern = f"%{query}%"

        stmt = stmt.where(
            Dish.name.ilike(pattern)
            | Restaurant.name.ilike(pattern)
            | Restaurant.cuisine.ilike(pattern)
        )

    budget = (
        max_price if max_price is not None
        else user.budget
    )

    stmt = stmt.where(Dish.price <= budget)

    if min_rating is not None:
        stmt = stmt.where(
            Restaurant.rating >= min_rating
        )

    if min_spice is not None:
        stmt = stmt.where(
            Dish.spice_level >= min_spice
        )

    stmt = stmt.order_by(
        Restaurant.rating.desc(),
        Dish.rating.desc()
    )

    rows = db.execute(stmt).all()
    results = {}

    for restaurant, dish in rows:
        if not is_diet_allowed(user.diet, dish):
            continue

        if not is_allergen_safe(
            user.allergens, dish.allergens
        ):
            continue

        item = dish_response(dish, restaurant, user)
        eta = item["eta_minutes"]

        if max_eta is not None:
            if eta is None or eta > max_eta:
                continue

        if restaurant.id not in results:
            if len(results) >= limit:
                continue

            results[restaurant.id] = {
                **safe_restaurant_data(restaurant),
                "matching_dishes": []
            }

        results[restaurant.id]["matching_dishes"].append(
            item
        )

    return list(results.values())


def get_menu(db, user, restaurant_id):
    restaurant = db.get(Restaurant, restaurant_id)

    if restaurant is None:
        return None

    if restaurant.city.lower() != user.city.lower():
        return None

    if not restaurant.is_open:
        return {
            **safe_restaurant_data(restaurant),
            "dishes": [],
            "message": "Restaurant is closed"
        }

    dishes = db.scalars(
        select(Dish).where(
            Dish.restaurant_id == restaurant_id
        )
    ).all()

    eligible = [
        dish_response(dish, restaurant, user)
        for dish in dishes
        if is_diet_allowed(user.diet, dish)
        and is_allergen_safe(
            user.allergens, dish.allergens
        )
    ]

    return {
        **safe_restaurant_data(restaurant),
        "dishes": eligible
    }
