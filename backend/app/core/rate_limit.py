"""Distributed Redis & development in-memory sliding-window API rate limiter."""

from collections import defaultdict, deque
from dataclasses import dataclass
import ipaddress
import math
import threading
import time
from typing import Protocol
import uuid

from fastapi import Request
from fastapi.responses import JSONResponse
import redis
from redis.exceptions import RedisError

from app.core.config import Settings, sanitize_redis_url
from app.core.logging import get_logger

logger = get_logger("rate_limit")

_REDIS_SLIDING_WINDOW_LUA = """
if redis.replicate_commands then
    redis.replicate_commands()
end
local key = KEYS[1]
local window_ms = tonumber(ARGV[1])
local max_requests = tonumber(ARGV[2])
local member_id = ARGV[3]

local t = redis.call('TIME')
local now_ms = tonumber(t[1]) * 1000 + math.floor(tonumber(t[2]) / 1000)
local cutoff = now_ms - window_ms

redis.call('ZREMRANGEBYSCORE', key, '-inf', cutoff)
local current_count = redis.call('ZCARD', key)

if current_count >= max_requests then
    local oldest = redis.call('ZRANGE', key, 0, 0, 'WITHSCORES')
    local retry_after = 1
    if #oldest >= 2 then
        local reset_ms = tonumber(oldest[2]) + window_ms - now_ms
        retry_after = math.max(1, math.ceil(reset_ms / 1000))
    end
    redis.call('PEXPIRE', key, window_ms)
    return {0, 0, retry_after}
end

redis.call('ZADD', key, now_ms, member_id)
redis.call('PEXPIRE', key, window_ms)
local remaining = math.max(0, max_requests - current_count - 1)
return {1, remaining, 0}
"""


@dataclass(frozen=True)
class RateLimitRule:
    bucket: str
    max_requests: int
    window_seconds: int


class RateLimitBackendError(RuntimeError):
    """Raised when the distributed rate-limit backend is unavailable."""


class RateLimitStore(Protocol):
    def check_and_record(self, key: str, max_requests: int, window_seconds: int) -> tuple[bool, int, int]:
        ...


def parse_limit(spec: str, bucket: str) -> RateLimitRule:
    parts = spec.strip().split("/")
    if len(parts) != 2:
        raise ValueError(f"Invalid rate limit spec '{spec}' for '{bucket}', expected '<count>/<seconds>'.")
    return RateLimitRule(bucket=bucket, max_requests=int(parts[0]), window_seconds=int(parts[1]))


def parse_trusted_proxies(proxies: list[str]) -> list[ipaddress.IPv4Network | ipaddress.IPv6Network]:
    nets: list[ipaddress.IPv4Network | ipaddress.IPv6Network] = []
    for item in proxies:
        s = item.strip()
        if s:
            nets.append(ipaddress.ip_network(s, strict=False))
    return nets


def _is_trusted_ip(ip_str: str, trusted_nets: list[ipaddress.IPv4Network | ipaddress.IPv6Network]) -> bool:
    try:
        addr = ipaddress.ip_address(ip_str)
    except ValueError:
        return False
    return any(addr in net for net in trusted_nets)


def resolve_client_ip(request: Request, trusted_nets: list[ipaddress.IPv4Network | ipaddress.IPv6Network]) -> str:
    """Resolve client IP, trusting X-Forwarded-For only when the immediate peer is a trusted proxy."""
    peer_ip = request.client.host if request.client else "unknown"
    if not trusted_nets or not _is_trusted_ip(peer_ip, trusted_nets):
        return peer_ip

    xff = request.headers.get("X-Forwarded-For")
    if not xff:
        return peer_ip

    hops = [h.strip() for h in xff.split(",") if h.strip()]
    # Walk right-to-left skipping known trusted proxies to find the originating client IP
    for hop in reversed(hops):
        try:
            ipaddress.ip_address(hop)
        except ValueError:
            return peer_ip
        if not _is_trusted_ip(hop, trusted_nets):
            return hop
    return hops[0] if hops else peer_ip


class InMemorySlidingWindowStore:
    """Thread-safe in-memory sliding-window store for development/test only."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._hits: dict[str, deque[float]] = defaultdict(deque)

    def check_and_record(self, key: str, max_requests: int, window_seconds: int) -> tuple[bool, int, int]:
        now = time.monotonic()
        cutoff = now - window_seconds
        with self._lock:
            q = self._hits[key]
            while q and q[0] <= cutoff:
                q.popleft()
            if len(q) >= max_requests:
                retry_after = max(1, math.ceil(q[0] + window_seconds - now))
                return False, 0, retry_after
            q.append(now)
            remaining = max(0, max_requests - len(q))
            return True, remaining, 0


class RedisRateLimitStore:
    """Atomic Redis sliding-window rate-limit store using a Lua script and sorted sets."""

    def __init__(
        self,
        redis_url: str,
        timeout_seconds: float = 1.5,
        key_prefix: str = "uniguide:rl",
        client: redis.Redis | None = None,
    ) -> None:
        self._sanitized_url = sanitize_redis_url(redis_url)
        self._key_prefix = key_prefix.strip(":") or "uniguide:rl"
        self._client = client or redis.Redis.from_url(
            redis_url,
            socket_timeout=timeout_seconds,
            socket_connect_timeout=timeout_seconds,
            decode_responses=True,
        )
        self._script = self._client.register_script(_REDIS_SLIDING_WINDOW_LUA)

    def ping(self) -> None:
        try:
            if not self._client.ping():
                raise RateLimitBackendError(f"Redis ping returned falsy for {self._sanitized_url}")
        except (RedisError, OSError) as exc:
            raise RateLimitBackendError(
                f"Redis rate-limit backend unreachable at {self._sanitized_url}: {type(exc).__name__}"
            ) from exc

    def check_and_record(self, key: str, max_requests: int, window_seconds: int) -> tuple[bool, int, int]:
        redis_key = f"{self._key_prefix}:{key}"
        window_ms = max(1, int(window_seconds * 1000))
        member_id = f"{time.time_ns()}:{uuid.uuid4().hex}"
        try:
            res = self._script(keys=[redis_key], args=[window_ms, max_requests, member_id])
            allowed = bool(int(res[0]))
            remaining = int(res[1])
            retry_after = int(res[2])
            return allowed, remaining, retry_after
        except (RedisError, OSError, ValueError, TypeError) as exc:
            logger.error("rate_limit_backend_error", backend=self._sanitized_url, error_type=type(exc).__name__)
            raise RateLimitBackendError(
                f"Rate-limit backend failure at {self._sanitized_url}: {type(exc).__name__}"
            ) from exc


def classify_request_rule(path: str, rules: dict[str, RateLimitRule]) -> RateLimitRule | None:
    if path in ("/api/v1/health", "/api/v1/ready"):
        return None
    if path == "/api/v1/auth/login":
        return rules["auth_login"]
    if path == "/api/v1/auth/mfa/verify":
        return rules["auth_mfa"]
    if path == "/api/v1/auth/refresh":
        return rules["auth_refresh"]
    if path == "/api/v1/public/compare":
        return rules["public_compare"]
    if path.startswith("/api/v1/public"):
        return rules["public_read"]
    if path.startswith("/api/v1/admin"):
        return rules["admin_write"]
    return None


def build_rate_limit_rules(settings: Settings) -> dict[str, RateLimitRule]:
    return {
        "auth_login": parse_limit(settings.rate_limit_auth_login, "auth_login"),
        "auth_mfa": parse_limit(settings.rate_limit_auth_mfa, "auth_mfa"),
        "auth_refresh": parse_limit(settings.rate_limit_auth_refresh, "auth_refresh"),
        "public_read": parse_limit(settings.rate_limit_public_read, "public_read"),
        "public_compare": parse_limit(settings.rate_limit_public_compare, "public_compare"),
        "admin_write": parse_limit(settings.rate_limit_admin_write, "admin_write"),
    }


def create_rate_limit_store(settings: Settings) -> RateLimitStore:
    env = settings.app_env.strip().lower()
    url = (settings.rate_limit_storage_url or "").strip()
    if url:
        store = RedisRateLimitStore(
            redis_url=url,
            timeout_seconds=settings.rate_limit_redis_timeout_seconds,
            key_prefix=settings.rate_limit_key_prefix,
        )
        store.ping()
        return store

    if env == "production":
        raise RateLimitBackendError(
            "Production startup rejected: RATE_LIMIT_STORAGE_URL is mandatory and cannot fall back to in-memory storage."
        )
    return InMemorySlidingWindowStore()


def register_rate_limiter(app, settings: Settings, store: RateLimitStore | None = None) -> None:
    if not settings.rate_limit_enabled:
        return
    limiter_store = store or create_rate_limit_store(settings)
    rules = build_rate_limit_rules(settings)
    trusted_nets = parse_trusted_proxies(settings.trusted_proxies)

    @app.middleware("http")
    async def rate_limit_middleware(request: Request, call_next):
        rule = classify_request_rule(request.url.path, rules)
        if rule is None:
            return await call_next(request)

        client_ip = resolve_client_ip(request, trusted_nets)
        key = f"{rule.bucket}:{client_ip}"
        try:
            allowed, remaining, retry_after = limiter_store.check_and_record(
                key, rule.max_requests, rule.window_seconds
            )
        except RateLimitBackendError:
            # Fail closed: never silently disable rate limiting when distributed store is unavailable
            return JSONResponse(
                status_code=503,
                headers={"Retry-After": "5"},
                content={
                    "error": {
                        "code": "RATE_LIMIT_BACKEND_UNAVAILABLE",
                        "message": "Rate limiting service is temporarily unavailable.",
                        "request_id": getattr(request.state, "request_id", None),
                        "details": [],
                    }
                },
            )

        if not allowed:
            return JSONResponse(
                status_code=429,
                headers={
                    "Retry-After": str(retry_after),
                    "X-RateLimit-Limit": str(rule.max_requests),
                    "X-RateLimit-Remaining": "0",
                },
                content={
                    "error": {
                        "code": "RATE_LIMIT_EXCEEDED",
                        "message": f"Rate limit exceeded for {rule.bucket}. Retry after {retry_after}s.",
                        "request_id": getattr(request.state, "request_id", None),
                        "details": [],
                    }
                },
            )

        response = await call_next(request)
        response.headers["X-RateLimit-Limit"] = str(rule.max_requests)
        response.headers["X-RateLimit-Remaining"] = str(remaining)
        return response
