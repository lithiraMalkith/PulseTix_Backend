from fastapi import APIRouter, Request
from fastapi.responses import RedirectResponse
from app.core.auth import oauth, create_session_token, SESSION_COOKIE, MAX_AGE
from app.core.config import settings

router = APIRouter(prefix="/admin", tags=["admin-auth"])


@router.get("/auth/google")
async def google_login(request: Request):
    """Redirect to Google OAuth."""
    redirect_uri = f"{settings.base_url}/admin/auth/callback"
    return await oauth.google.authorize_redirect(request, redirect_uri)


@router.get("/auth/callback")
async def auth_callback(request: Request):
    """Handle Google OAuth callback."""
    try:
        token = await oauth.google.authorize_access_token(request)
    except Exception:
        return RedirectResponse(url="/admin/login?error=oauth_failed")

    user_info = token.get("userinfo") or {}
    email = user_info.get("email", "")

    # Check whitelist
    if email not in settings.admin_email_list:
        return RedirectResponse(url="/admin/login?error=unauthorized")

    # Issue session cookie
    session_token = create_session_token(email)
    response = RedirectResponse(url="/admin/dashboard", status_code=302)
    response.set_cookie(
        key=SESSION_COOKIE,
        value=session_token,
        httponly=True,
        max_age=MAX_AGE,
        samesite="lax",
        secure=False,   # Set True in production with HTTPS
    )
    return response


@router.get("/logout")
async def logout():
    response = RedirectResponse(url="/admin/login", status_code=302)
    response.delete_cookie(SESSION_COOKIE)
    return response
