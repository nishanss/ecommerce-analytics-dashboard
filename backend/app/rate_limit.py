from slowapi import Limiter
from slowapi.util import get_remote_address

from app.config import get_settings

settings = get_settings()

# Keyed by client IP. `default_limits` applies to every route unless a route
# overrides it with its own @limiter.limit(...) decorator.
limiter = Limiter(
    key_func=get_remote_address,
    default_limits=[f"{settings.rate_limit_per_minute}/minute"],
)

