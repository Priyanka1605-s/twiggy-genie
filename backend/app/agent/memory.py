import asyncio
from dataclasses import dataclass, field


@dataclass
class Conversation:
    messages: list = field(default_factory=list)
    extra_allergens: set = field(default_factory=set)
    budget_limit: int | None = None
    pending_order: dict | None = None
    confirmation_stage: str | None = None
    lock: asyncio.Lock = field(default_factory=asyncio.Lock)


conversations: dict[str, Conversation] = {}


def get_conversation(user_id: str) -> Conversation:
    if user_id not in conversations:
        conversations[user_id] = Conversation()

    return conversations[user_id]


def reset_conversation(user_id: str):
    conversations.pop(user_id, None)


