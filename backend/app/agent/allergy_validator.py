from app.database import SessionLocal
from app.models import Dish
from app.guardrails.allergens import conflicting_allergens


async def validate_allergens(
    session, name, arguments, allergens
):
    if not allergens:
        return

    if name in {"add_to_cart", "update_cart"}:

        if arguments.get("quantity", 1) == 0:
            return

        with SessionLocal() as db:
            dish = db.get(Dish, arguments["dish_id"])

            if dish is None:
                raise ValueError("Dish not found")

            conflicts = conflicting_allergens(
                allergens,
                dish.allergens
            )

            if conflicts:
                raise ValueError(
                    "Dish conflicts with your allergy restrictions: "
                    + ", ".join(sorted(conflicts))
                )

    if name == "preview_order":

        result = await session.call_tool(
            "view_cart", arguments={}
        )

        if result.isError or result.structuredContent is None:
            raise ValueError("Unable to verify cart allergies")

        for item in result.structuredContent["items"]:

            conflicts = conflicting_allergens(
                allergens,
                item["allergens"]
            )

            if conflicts:
                raise ValueError(
                    f"Remove {item['name']} before ordering. "
                    "Allergy conflict: "
                    + ", ".join(sorted(conflicts))
                )


def filter_allergy_results(name, result, allergens):

    if not allergens:
        return result

    def safe(dish):
        return (
            "allergens" in dish
            and not conflicting_allergens(
                allergens, dish["allergens"]
            )
        )

    if name == "search_restaurants":
        restaurants = result.get("restaurants", [])

        for restaurant in restaurants:
            restaurant["matching_dishes"] = [
                dish
                for dish in restaurant.get("matching_dishes", [])
                if safe(dish)
            ]

        result["restaurants"] = [
            restaurant
            for restaurant in restaurants
            if restaurant["matching_dishes"]
        ]

        result["count"] = len(result["restaurants"])

    if name == "get_menu" and "dishes" in result:
        result["dishes"] = [
            dish for dish in result["dishes"]
            if safe(dish)
        ]

    return result
