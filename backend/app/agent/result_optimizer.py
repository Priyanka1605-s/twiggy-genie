def compact_dish(dish):
    fields = (
        "id",
        "restaurant_id",
        "restaurant_name",
        "name",
        "veg_type",
        "jain_friendly",
        "spice_level",
        "allergens",
        "price",
        "rating",
        "eta_minutes",
    )

    return {
        key: dish[key]
        for key in fields
        if key in dish
    }


def compact_tool_result(tool_name, result):
    if not isinstance(result, dict):
        return result

    if result.get("is_error"):
        return result

    if tool_name == "search_restaurants":
        restaurants = []

        for restaurant in result.get("restaurants", [])[:3]:
            compact = {
                key: restaurant[key]
                for key in (
                    "id",
                    "name",
                    "city",
                    "cuisine",
                    "rating",
                    "is_open",
                )
                if key in restaurant
            }

            dishes = restaurant.get("matching_dishes", [])

            compact["matching_dishes"] = [
                compact_dish(dish)
                for dish in dishes[:6]
            ]

            compact["total_matching_dishes"] = len(dishes)

            restaurants.append(compact)

        return {
            "count": len(restaurants),
            "restaurants": restaurants,
            "results_limited": True,
        }

    if tool_name == "get_menu":
        compact = dict(result)
        dishes = result.get("dishes", [])

        compact["dishes"] = [
            compact_dish(dish)
            for dish in dishes[:12]
        ]

        compact["total_matching_dishes"] = len(dishes)
        compact["results_limited"] = len(dishes) > 12

        return compact

    return result
