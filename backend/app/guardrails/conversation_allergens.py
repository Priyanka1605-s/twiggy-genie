import re

from app.guardrails.allergens import normalize_allergens


ALLERGEN_TERMS = (
    r"tree[_ -]?nuts?|peanuts?|groundnuts?|nuts|"
    r"dairy|milk|lactose|gluten|wheat|eggs?|"
    r"shellfish|prawns?|shrimp|crab|soybeans?|soy|soya"
)


def extract_allergens(message):
    result = set()

    patterns = [
        r"(?:allergic to|allergy to|avoid|without|no)\s+([^.!?;\n]+)",
        r"([^.!?;\n]+?)\s+allergy\b"
    ]

    for pattern in patterns:
        for match in re.finditer(
            pattern, message, re.IGNORECASE
        ):
            terms = re.findall(
                rf"\b(?:{ALLERGEN_TERMS})\b",
                match.group(1),
                re.IGNORECASE
            )

            result.update(normalize_allergens(terms))

    return result
