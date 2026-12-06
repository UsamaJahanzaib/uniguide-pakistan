"""Stage 10 & 11 Unit Tests: Config guards, error masking, docs toggle, request size limit, and rate-limiter."""

from fastapi import APIRouter
from fastapi.testclient import TestClient
from pydantic import ValidationError
import pytest

from app.core.config import Settings, sanitize_redis_url
from app.core.rate_limit import InMemorySlidingWindowStore, parse_trusted_proxies
from app.main import create_app


def test_production_requires_non_default_jwt_and_redis():
    with pytest.raises(ValidationError):
        Settings(app_env="production", jwt_secret_key="dev-only-override-via-env-min-32-chars", rate_limit_storage_url="redis://127.0.0.1:6379/0")
    with pytest.raises(ValidationError):
        Settings(app_env="production", jwt_secret_key="a" * 40, rate_limit_storage_url=None)
    with pytest.raises(ValidationError):
        Settings(app_env="production", jwt_secret_key="a" * 40, rate_limit_storage_url="memory://bad")


def test_sanitize_redis_url_redacts_password():
    assert "topsecret" not in sanitize_redis_url("redis://user:topsecret@redis.internal:6379/0")


def test_request_size_limit_413():
    app = create_app(Settings(app_env="development", max_request_bytes=64, rate_limit_enabled=False))
    with TestClient(app) as client:
        resp = client.post("/api/v1/auth/login", content=b"x" * 128, headers={"Content-Type": "application/json"})
        assert resp.status_code == 413
        assert resp.json()["error"]["code"] == "REQUEST_TOO_LARGE"


def test_unhandled_exception_masks_stack_trace():
    app = create_app(Settings(app_env="development", rate_limit_enabled=False))
    r = APIRouter()

    @r.get("/boom")
    def boom():
        raise RuntimeError("sensitive internal db string")

    app.include_router(r)
    with TestClient(app, raise_server_exceptions=False) as client:
        resp = client.get("/boom")
        assert resp.status_code == 500
        body = resp.json()
        assert body["error"]["code"] == "INTERNAL_SERVER_ERROR"
        assert "sensitive internal db string" not in str(body)


def test_docs_disabled_in_production_by_default():
    app = create_app(Settings(
        app_env="production",
        jwt_secret_key="z" * 40,
        rate_limit_enabled=False,
    ))
    with TestClient(app) as client:
        assert client.get("/docs").status_code == 404
        assert client.get("/redoc").status_code == 404
        assert client.get("/openapi.json").status_code == 404


def test_trusted_proxies_and_in_memory_store():
    nets = parse_trusted_proxies(["127.0.0.1", "10.0.0.0/8"])
    assert len(nets) == 2
    store = InMemorySlidingWindowStore()
    assert store.check_and_record("k1", 1, 10)[0] is True
    assert store.check_and_record("k1", 1, 10)[0] is False
