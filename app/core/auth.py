from authlib.integrations.starlette_client import OAuth
from starlette.requests import Request
from starlette.responses import RedirectResponse
from itsdangerous import URLSafeTimedSerializer
from app.core.config import settings

# ─── OAuth Setup ────────────────────────────────────────────────────────────
oauth = OAuth()
oauth.register(
    name="google",
    client_id=settings.google_client_id,
    client_secret=settings.google_client_secret,
    server_metadata_url="https://accounts.google.com/.well-known/openid-configuration",
    client_kwargs={"scope": "openid email profile"},
)

# ─── Session Serialiser ─────────────────────────────────────────────────────
_serializer = URLSafeTimedSerializer(settings.secret_key)
SESSION_COOKIE = "admin_session"
MAX_AGE = 60 * 60 * 8  # 8 hours


def create_session_token(email: str) -> str:
    return _serializer.dumps({"email": email})


def verify_session_token(token: str, max_age: int = MAX_AGE) -> dict | None:
    try:
        return _serializer.loads(token, max_age=max_age)
    except Exception:
        return None


def get_current_admin(request: Request) -> dict | None:
    """Return admin payload from cookie, or None if not authenticated."""
    token = request.cookies.get(SESSION_COOKIE)
    if not token:
        return None
    return verify_session_token(token)


def require_admin(request: Request) -> dict:
    """Raise redirect if not authenticated."""
    admin = get_current_admin(request)
    if not admin:
        raise _RedirectException("/admin/login")
    return admin


class _RedirectException(Exception):
    def __init__(self, url: str):
        self.url = url
