
ALIASES = {
    "peanuts": "peanut",
    "groundnut": "peanut",
    "groundnuts": "peanut",
    "eggs": "egg",
    "milk": "dairy",
    "lactose": "dairy",
    "tree nuts": "nuts",
    "tree nut": "nuts",
    "prawns": "shellfish",
    "prawn": "shellfish",
    "shrimp": "shellfish",
    "crab": "shellfish",
    "soybean": "soy",
    "soya": "soy"
}


def normalize_allergen(value):
    value = value.strip().lower()
    return ALIASES.get(value, value)


def conflicting_allergens(user_allergens, dish_allergens):
    restricted = {
        normalize_allergen(item)
        for item in (user_allergens or [])
    }

    ingredients = {
        normalize_allergen(item)
        for item in (dish_allergens or [])
    }

    return sorted(restricted.intersection(ingredients))


def is_allergen_safe(user_allergens, dish_allergens):
    return not conflicting_allergens(
        user_allergens,
        dish_allergens
    )
