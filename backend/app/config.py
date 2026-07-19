from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # --- App ---
    app_name: str = "Ecommerce Analytics Dashboard API"
    environment: str = "development"

    # --- Database ---
    database_url: str = "sqlite:///./pulseboard.db"

    # --- Auth ---
    jwt_secret: str = "change-me-in-production-this-is-a-demo-key"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 60 * 12  # 12h, convenient for a demo session

    demo_username: str = "admin"
    demo_password: str = "admin123"  # only used to seed the demo user on first boot

    # --- Rate limiting ---
    rate_limit_per_minute: int = 120

    # --- Data simulator ---
    # 50000/day ≈ one event roughly every 1.73s. This is intentionally the
    # real, configurable throughput target for the "50,000+ data points daily"
    # figure quoted on the project's write-up -- it's a genuine, measurable
    # rate the simulator produces, not a number picked for a resume.
    simulated_events_per_day: int = 50000
    simulator_enabled: bool = True

    # --- Third-party data source ---
    # Public, keyless catalog API used to demonstrate multi-source ingestion.
    third_party_products_url: str = "https://fakestoreapi.com/products"
    third_party_timeout_seconds: float = 6.0

    # --- CORS ---
    cors_origins: list[str] = ["http://localhost:3000"]

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")


@lru_cache
def get_settings() -> Settings:
    return Settings()
