import re


ALIASES = {
    "peanuts": "peanut",
    "groundnut": "peanut",
    "groundnuts": "peanut",
    "tree nuts": "tree nut",
    "nuts": "tree nut",
    "eggs": "egg",
    "milk": "dairy",
    "lactose": "dairy",
    "prawns": "shellfish",
    "prawn": "shellfish",
    "shrimp": "shellfish",
    "crab": "shellfish",
    "soybean": "soy",
    "soya": "soy",
    "wheat": "gluten"
}


def normalize_allergen(value):
    value = str(value).lower().strip()
    value = re.sub(r"[_-]+", " ", value)
    value = re.sub(r"\s+", " ", value)

    return ALIASES.get(value, value)


def normalize_allergens(values):
    result = set()

    for value in values or []:
        normalized = normalize_allergen(value)

        if str(value).lower().strip() == "nuts":
            result.update({"peanut", "tree nut"})
        else:
            result.add(normalized)

    return result


def conflicting_allergens(user_allergens, dish_allergens):
    return (
        normalize_allergens(user_allergens)
        & normalize_allergens(dish_allergens)
    )


def is_allergen_safe(user_allergens, dish_allergens):
    return not conflicting_allergens(
        user_allergens,
        dish_allergens
    )
