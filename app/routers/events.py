from fastapi import APIRouter, HTTPException, Depends, Request
from typing import List
from app.schemas.schemas import EventCreate, EventUpdate, EventOut
from app.core.database import supabase_admin
from app.core.auth import get_current_admin
import uuid

router = APIRouter(prefix="/api/events", tags=["events"])


def _admin_required(request: Request):
    admin = get_current_admin(request)
    if not admin:
        raise HTTPException(status_code=401, detail="Not authenticated")
    return admin


# ─── Public: list all events ─────────────────────────────────────────────────

@router.get("/", response_model=List[EventOut])
async def list_events():
    res = supabase_admin.table("events").select("*").order("date").execute()
    events = res.data or []
    # Enrich with ticket stats
    enriched = []
    for ev in events:
        stats = _get_event_ticket_stats(ev["id"])
        enriched.append({**ev, **stats})
    return enriched


# ─── Public: single event ────────────────────────────────────────────────────

@router.get("/{event_id}", response_model=EventOut)
async def get_event(event_id: str):
    res = supabase_admin.table("events").select("*").eq("id", event_id).single().execute()
    if not res.data:
        raise HTTPException(status_code=404, detail="Event not found")
    stats = _get_event_ticket_stats(event_id)
    return {**res.data, **stats}


# ─── Admin: create event ─────────────────────────────────────────────────────

@router.post("/", response_model=EventOut, status_code=201)
async def create_event(payload: EventCreate, admin=Depends(_admin_required)):
    data = payload.model_dump()
    data["id"] = str(uuid.uuid4())
    res = supabase_admin.table("events").insert(data).execute()
    if not res.data:
        raise HTTPException(status_code=500, detail="Failed to create event")
    return {**res.data[0], "tickets_sold": 0, "revenue": 0.0}


# ─── Admin: update event ─────────────────────────────────────────────────────

@router.patch("/{event_id}", response_model=EventOut)
async def update_event(event_id: str, payload: EventUpdate, admin=Depends(_admin_required)):
    updates = {k: v for k, v in payload.model_dump().items() if v is not None}
    if not updates:
        raise HTTPException(status_code=400, detail="No fields to update")
    res = supabase_admin.table("events").update(updates).eq("id", event_id).execute()
    if not res.data:
        raise HTTPException(status_code=404, detail="Event not found")
    stats = _get_event_ticket_stats(event_id)
    return {**res.data[0], **stats}


# ─── Admin: delete event ─────────────────────────────────────────────────────

@router.delete("/{event_id}", status_code=204)
async def delete_event(event_id: str, admin=Depends(_admin_required)):
    # Also delete related tickets
    supabase_admin.table("tickets").delete().eq("event_id", event_id).execute()
    res = supabase_admin.table("events").delete().eq("id", event_id).execute()
    if not res.data:
        raise HTTPException(status_code=404, detail="Event not found")


# ─── Helper ──────────────────────────────────────────────────────────────────

def _get_event_ticket_stats(event_id: str) -> dict:
    res = supabase_admin.table("tickets").select("quantity, total_price").eq("event_id", event_id).execute()
    tickets = res.data or []
    sold = sum(t["quantity"] for t in tickets)
    revenue = sum(t["total_price"] for t in tickets)
    return {"tickets_sold": sold, "revenue": revenue}
