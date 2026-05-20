from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from app.core.auth import get_current_admin
from app.core.database import supabase_admin
import os

router = APIRouter(tags=["admin-ui"])

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
templates = Jinja2Templates(directory=os.path.join(BASE_DIR, "templates"))


def _check_admin(request: Request):
    admin = get_current_admin(request)
    if not admin:
        return None
    return admin


# ─── Login Page ──────────────────────────────────────────────────────────────

@router.get("/admin/login", response_class=HTMLResponse)
async def login_page(request: Request):
    admin = _check_admin(request)
    if admin:
        return RedirectResponse("/admin/dashboard")
    error = request.query_params.get("error", "")
    return templates.TemplateResponse("login.html", {"request": request, "error": error})


# ─── Dashboard ───────────────────────────────────────────────────────────────

@router.get("/admin/dashboard", response_class=HTMLResponse)
async def dashboard(request: Request):
    admin = _check_admin(request)
    if not admin:
        return RedirectResponse("/admin/login")

    events_res = supabase_admin.table("events").select("*").order("date").execute()
    events = events_res.data or []

    tickets_res = supabase_admin.table("tickets").select("event_id, quantity, total_price").execute()
    tickets = tickets_res.data or []

    agg: dict = {}
    for t in tickets:
        eid = t["event_id"]
        agg.setdefault(eid, {"sold": 0, "revenue": 0.0})
        agg[eid]["sold"] += t["quantity"]
        agg[eid]["revenue"] += t["total_price"]

    for ev in events:
        eid = ev["id"]
        ev["tickets_sold"] = agg.get(eid, {}).get("sold", 0)
        ev["revenue"] = round(agg.get(eid, {}).get("revenue", 0.0), 2)
        total = ev.get("total_tickets", 1) or 1
        ev["occupancy"] = round((ev["tickets_sold"] / total) * 100, 1)

    total_revenue = round(sum(t["total_price"] for t in tickets), 2)
    total_sold = sum(t["quantity"] for t in tickets)

    return templates.TemplateResponse("dashboard.html", {
        "request": request,
        "admin": admin,
        "events": events,
        "total_revenue": total_revenue,
        "total_sold": total_sold,
        "total_events": len(events),
    })


# ─── Event Detail ─────────────────────────────────────────────────────────────

@router.get("/admin/events/{event_id}", response_class=HTMLResponse)
async def event_detail(request: Request, event_id: str):
    admin = _check_admin(request)
    if not admin:
        return RedirectResponse("/admin/login")

    ev_res = supabase_admin.table("events").select("*").eq("id", event_id).single().execute()
    if not ev_res.data:
        return RedirectResponse("/admin/dashboard")
    event = ev_res.data

    tickets_res = supabase_admin.table("tickets").select("*").eq("event_id", event_id).order("purchased_at", desc=True).execute()
    tickets = tickets_res.data or []

    sold = sum(t["quantity"] for t in tickets)
    revenue = round(sum(t["total_price"] for t in tickets), 2)
    total = event.get("total_tickets", 1) or 1
    occupancy = round((sold / total) * 100, 1)

    return templates.TemplateResponse("event_detail.html", {
        "request": request,
        "admin": admin,
        "event": event,
        "tickets": tickets,
        "tickets_sold": sold,
        "revenue": revenue,
        "occupancy": occupancy,
    })
