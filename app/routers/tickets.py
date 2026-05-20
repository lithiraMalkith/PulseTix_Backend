from fastapi import APIRouter, HTTPException, Depends, Request
from typing import List
from app.schemas.schemas import TicketCreate, TicketOut, DashboardStats, EventStats, TIER_MULTIPLIERS
from app.core.database import supabase_admin
from app.core.auth import get_current_admin
import uuid

router = APIRouter(prefix="/api/tickets", tags=["tickets"])


def _admin_required(request: Request):
    admin = get_current_admin(request)
    if not admin:
        raise HTTPException(status_code=401, detail="Not authenticated")
    return admin


# ─── Public: purchase ticket ─────────────────────────────────────────────────

@router.post("/", response_model=TicketOut, status_code=201)
async def purchase_ticket(payload: TicketCreate):
    # Fetch event
    ev_res = supabase_admin.table("events").select("*").eq("id", payload.event_id).single().execute()
    if not ev_res.data:
        raise HTTPException(status_code=404, detail="Event not found")
    event = ev_res.data

    # Check availability
    sold_res = supabase_admin.table("tickets").select("quantity").eq("event_id", payload.event_id).execute()
    sold = sum(t["quantity"] for t in (sold_res.data or []))
    available = event["total_tickets"] - sold
    if payload.quantity > available:
        raise HTTPException(status_code=400, detail=f"Only {available} tickets remaining")

    multiplier = TIER_MULTIPLIERS.get(payload.tier, 1.0)
    unit_price = event["price"] * multiplier

    ticket_data = {
        "id": str(uuid.uuid4()),
        "event_id": payload.event_id,
        "buyer_name": payload.buyer_name,
        "buyer_email": payload.buyer_email,
        "quantity": payload.quantity,
        "tier": payload.tier,
        "total_price": round(unit_price * payload.quantity, 2),
    }
    res = supabase_admin.table("tickets").insert(ticket_data).execute()
    if not res.data:
        raise HTTPException(status_code=500, detail="Failed to create ticket")
    return res.data[0]


# ─── Admin: list tickets for a specific event ─────────────────────────────────

@router.get("/event/{event_id}", response_model=List[TicketOut])
async def list_event_tickets(event_id: str, admin=Depends(_admin_required)):
    res = supabase_admin.table("tickets").select("*").eq("event_id", event_id).order("purchased_at", desc=True).execute()
    return res.data or []


# ─── Admin: dashboard stats ───────────────────────────────────────────────────

@router.get("/admin/dashboard", response_model=DashboardStats)
async def dashboard_stats(admin=Depends(_admin_required)):
    events_res = supabase_admin.table("events").select("*").execute()
    events = events_res.data or []

    tickets_res = supabase_admin.table("tickets").select("event_id, quantity, total_price").execute()
    tickets = tickets_res.data or []

    # Aggregate per event
    agg: dict[str, dict] = {}
    for t in tickets:
        eid = t["event_id"]
        if eid not in agg:
            agg[eid] = {"sold": 0, "revenue": 0.0}
        agg[eid]["sold"] += t["quantity"]
        agg[eid]["revenue"] += t["total_price"]

    event_stats: List[EventStats] = []
    total_sold = 0
    total_revenue = 0.0

    for ev in events:
        eid = ev["id"]
        sold = agg.get(eid, {}).get("sold", 0)
        revenue = agg.get(eid, {}).get("revenue", 0.0)
        total_tickets = ev.get("total_tickets", 1)
        occupancy = round((sold / total_tickets) * 100, 1) if total_tickets else 0.0
        total_sold += sold
        total_revenue += revenue
        event_stats.append(EventStats(
            event_id=eid,
            title=ev["title"],
            tickets_sold=sold,
            total_tickets=total_tickets,
            revenue=revenue,
            occupancy_percent=occupancy,
        ))

    return DashboardStats(
        total_events=len(events),
        total_tickets_sold=total_sold,
        total_revenue=round(total_revenue, 2),
        events=event_stats,
    )
