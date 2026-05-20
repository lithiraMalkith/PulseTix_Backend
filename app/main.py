from fastapi import FastAPI, Request
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.sessions import SessionMiddleware
from contextlib import asynccontextmanager
import os

from app.core.config import settings
from app.routers import events, tickets, auth, admin_ui


@asynccontextmanager
async def lifespan(app: FastAPI):
    print("🎵 StageCraft Admin API starting up...")
    yield
    print("🎵 StageCraft Admin API shutting down...")


app = FastAPI(
    title="StageCraft — Musical Events API",
    description="Admin backend for managing musical events, tickets, and sales analytics.",
    version="1.0.0",
    lifespan=lifespan,
)

# ─── CORS middleware (allow Next.js frontend) ────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ─── Session middleware (required for OAuth) ─────────────────────────────────
app.add_middleware(
    SessionMiddleware,
    secret_key=settings.secret_key,
    max_age=60 * 60 * 8,
)

# ─── Routers ─────────────────────────────────────────────────────────────────
app.include_router(admin_ui.router)     # HTML pages
app.include_router(auth.router)         # OAuth login/logout
app.include_router(events.router)       # REST API
app.include_router(tickets.router)      # REST API

# ─── Root redirect ───────────────────────────────────────────────────────────
@app.get("/", include_in_schema=False)
async def root():
    return RedirectResponse("/admin/dashboard")


# ─── Exception handler for redirect errors ───────────────────────────────────
from app.core.auth import _RedirectException

@app.exception_handler(_RedirectException)
async def redirect_handler(request: Request, exc: _RedirectException):
    return RedirectResponse(exc.url)
