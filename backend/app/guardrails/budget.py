
from app.config import settings


def is_within_budget(total, budget):
    return total <= budget


def requires_extra_confirmation(total):
    return total > settings.HIGH_VALUE_ORDER_THRESHOLD
