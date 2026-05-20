from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    # Supabase
    supabase_url: str
    supabase_key: str
    supabase_service_key: str

    # OAuth
    google_client_id: str
    google_client_secret: str

    # App
    secret_key: str = "change-me-in-production"
    base_url: str = "http://localhost:8000"

    # Admin whitelist (comma-separated emails)
    admin_emails: str = ""

    @property
    def admin_email_list(self) -> List[str]:
        return [e.strip() for e in self.admin_emails.split(",") if e.strip()]

    class Config:
        env_file = ".env"


settings = Settings()
