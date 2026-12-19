"""Security Headers Middleware and In-Memory Rate Limiting."""

import time
from collections import defaultdict
from typing import Tuple
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse, Response

from app.core.config import settings


class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    """
    Middleware injecting strict HTTP security headers into all responses:
    - Content-Security-Policy
    - X-Content-Type-Options
    - X-Frame-Options
    - X-XSS-Protection
    - Referrer-Policy
    - Permissions-Policy
    """

    async def dispatch(self, request: Request, call_next) -> Response:
        response = await call_next(request)
        response.headers["Content-Security-Policy"] = (
            "default-src 'none'; frame-ancestors 'none'; base-uri 'none'"
        )
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["X-XSS-Protection"] = "1; mode=block"
        response.headers["X-Permitted-Cross-Domain-Policies"] = "none"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        response.headers["Permissions-Policy"] = "camera=(), microphone=(), geolocation=()"
        return response


class InMemoryRateLimiter:
    """
    Simple in-memory sliding-window rate limiter for client requests.
    Prevents API quota exhaustion and aggressive polling.
    """

    def __init__(self, requests_per_minute: int = 60):
        self.requests_per_minute = requests_per_minute
        self.window_seconds = 60.0
        self.requests = defaultdict(list)

    def check(self, client_ip: str) -> Tuple[bool, int]:
        """Checks rate limit and returns (allowed, remaining_requests)."""
        now = time.time()
        cutoff = now - self.window_seconds

        # Prune timestamps older than window
        recent = [t for t in self.requests[client_ip] if t > cutoff]
        self.requests[client_ip] = recent

        if len(recent) >= self.requests_per_minute:
            return False, 0

        recent.append(now)
        remaining = max(0, self.requests_per_minute - len(recent))
        return True, remaining

    def is_allowed(self, client_ip: str) -> bool:
        allowed, _ = self.check(client_ip)
        return allowed


rate_limiter = InMemoryRateLimiter(requests_per_minute=settings.RATE_LIMIT_PER_MINUTE)


class RateLimitMiddleware(BaseHTTPMiddleware):
    """Per-IP sliding-window rate limiting middleware returning HTTP 429 on overflow."""

    EXEMPT_PATHS = {"/api/health", "/", "/docs", "/redoc", "/openapi.json"}

    def __init__(self, app, limiter: InMemoryRateLimiter = rate_limiter):
        super().__init__(app)
        self.limiter = limiter

    async def dispatch(self, request: Request, call_next) -> Response:
        if request.url.path in self.EXEMPT_PATHS:
            return await call_next(request)

        client_ip = request.client.host if request.client else "unknown"
        allowed, remaining = self.limiter.check(client_ip)
        if not allowed:
            return JSONResponse(
                status_code=429,
                headers={
                    "Retry-After": "60",
                    "X-RateLimit-Limit": str(self.limiter.requests_per_minute),
                    "X-RateLimit-Remaining": "0",
                },
                content={
                    "success": False,
                    "error": {
                        "code": "RATE_LIMIT_EXCEEDED",
                        "message": "Too many requests. Please wait a minute before retrying.",
                    },
                },
            )

        response = await call_next(request)
        response.headers["X-RateLimit-Limit"] = str(self.limiter.requests_per_minute)
        response.headers["X-RateLimit-Remaining"] = str(remaining)
        return response
