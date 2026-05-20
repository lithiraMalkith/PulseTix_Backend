from pydantic import BaseModel, Field
from typing import List, Literal, Optional
from datetime import datetime


# ─── Tier definitions (server-side source of truth) ──────────────────────────

TierId = Literal["ga", "vip", "backstage"]

TIER_MULTIPLIERS: dict[str, float] = {
    "ga": 1.0,
    "vip": 1.8,
    "backstage": 3.0,
}


# ─── Event Schemas ───────────────────────────────────────────────────────────

class EventBase(BaseModel):
    title: str
    date: str                          # ISO date string  e.g. "2025-12-31"
    time: str                          # e.g. "20:00"
    venue: str
    city: str
    category: str
    price: float = Field(gt=0)
    image: str                         # URL
    description: str
    lineup: List[str] = []
    total_tickets: int = Field(gt=0, default=100)


class EventCreate(EventBase):
    pass


class EventUpdate(BaseModel):
    title: Optional[str] = None
    date: Optional[str] = None
    time: Optional[str] = None
    venue: Optional[str] = None
    city: Optional[str] = None
    category: Optional[str] = None
    price: Optional[float] = None
    image: Optional[str] = None
    description: Optional[str] = None
    lineup: Optional[List[str]] = None
    total_tickets: Optional[int] = None


class EventOut(EventBase):
    id: str
    created_at: Optional[str] = None
    tickets_sold: int = 0
    revenue: float = 0.0

    class Config:
        from_attributes = True


# ─── Ticket Schemas ──────────────────────────────────────────────────────────

class TicketCreate(BaseModel):
    event_id: str
    buyer_name: str
    buyer_email: str
    quantity: int = Field(gt=0, le=10)
    tier: TierId = "ga"


class TicketOut(BaseModel):
    id: str
    event_id: str
    buyer_name: str
    buyer_email: str
    quantity: int
    tier: str = "ga"
    total_price: float
    purchased_at: Optional[str] = None

    class Config:
        from_attributes = True


# ─── Stats Schemas ───────────────────────────────────────────────────────────

class EventStats(BaseModel):
    event_id: str
    title: str
    tickets_sold: int
    total_tickets: int
    revenue: float
    occupancy_percent: float


class DashboardStats(BaseModel):
    total_events: int
    total_tickets_sold: int
    total_revenue: float
    events: List[EventStats]
