from supabase import create_client, Client
from app.core.config import settings

# Public client (anon key) — for user-facing reads
supabase: Client = create_client(settings.supabase_url, settings.supabase_key)

# Service-role client — for admin writes, bypasses RLS
supabase_admin: Client = create_client(
    settings.supabase_url, settings.supabase_service_key
)
