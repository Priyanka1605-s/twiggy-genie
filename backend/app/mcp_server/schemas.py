from typing import Any
from pydantic import BaseModel, Field


class ToolResponse(BaseModel):
    success: bool
    data: dict[str, Any] = Field(default_factory=dict)
    error: str | None = None
    status_code: int | None = None


class SearchResponse(BaseModel):
    count: int
    restaurants: list[dict[str, Any]]


class CartResponse(BaseModel):
    items: list[dict[str, Any]]
    total: int
    budget: int
    within_budget: bool
    cart_version: int
    eta_minutes: int | None = None


class PreviewResponse(BaseModel):
    confirmation_id: str
    items: list[dict[str, Any]]
    total: int
    budget: int
    within_budget: bool
    eta_minutes: int | None = None
    delivery_address: str
    expires_at: str
    requires_confirmation: bool
    requires_extra_confirmation: bool
    message: str


class OrderResponse(BaseModel):
    order_id: str
    items: list[dict[str, Any]]
    total: int
    status: str
    eta_minutes: int
    delivery_address: str
    created_at: str
    updated_at: str
