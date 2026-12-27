import re


def extract_budget_limit(message):
    patterns = [
        r"(?:under|below|within|maximum budget(?: is| of)?|budget(?: is| of)?|up to|at most|no more than)\s*(?:rs\.?|inr|₹)?\s*([\d,]+)",
        r"(?:rs\.?|inr|₹)\s*([\d,]+)\s*(?:max|maximum|or less)"
    ]

    for pattern in patterns:
        match = re.search(pattern, message, re.IGNORECASE)

        if match:
            amount = int(match.group(1).replace(",", ""))

            if amount > 0:
                return amount

    return None


def enforce_conversation_budget(total, limit):
    if limit is not None and total > limit:
        raise ValueError(
            f"Total Rs. {total} exceeds your "
            f"conversation budget of Rs. {limit}."
        )
