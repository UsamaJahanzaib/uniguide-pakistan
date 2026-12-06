"""FastAPI application entrypoint with CORS, rate limiting, request size guard, and structured logging."""

import uuid
from fastapi import APIRouter, FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.v1 import admin_publication, admin_review, auth, health, preview, public
from app.core.config import Settings, get_settings
from app.core.exceptions import register_exception_handlers
from app.core.logging import configure_logging
from app.core.rate_limit import register_rate_limiter


def create_app(settings: Settings | None = None) -> FastAPI:
    cfg = settings or get_settings()
    configure_logging(cfg.log_level)

    docs_enabled = cfg.enable_api_docs if cfg.enable_api_docs is not None else (cfg.app_env.strip().lower() != "production")
    app = FastAPI(
        title=cfg.app_name,
        version="0.1.0",
        docs_url="/docs" if docs_enabled else None,
        redoc_url="/redoc" if docs_enabled else None,
        openapi_url="/openapi.json" if docs_enabled else None,
    )
    app.state.settings = cfg
    register_exception_handlers(app)

    register_rate_limiter(app, cfg)

    @app.middleware("http")
    async def enforce_max_request_size(request: Request, call_next):
        cl = request.headers.get("content-length")
        if cl and cl.isdigit() and int(cl) > cfg.max_request_bytes:
            return JSONResponse(
                status_code=413,
                content={
                    "error": {
                        "code": "REQUEST_TOO_LARGE",
                        "message": f"Request body exceeds maximum allowed size ({cfg.max_request_bytes} bytes).",
                        "request_id": getattr(request.state, "request_id", None),
                        "details": [],
                    }
                },
            )
        return await call_next(request)

    @app.middleware("http")
    async def attach_request_id(request: Request, call_next):
        req_id = request.headers.get("X-Request-ID") or str(uuid.uuid4())
        request.state.request_id = req_id
        response = await call_next(request)
        response.headers["X-Request-ID"] = req_id
        return response

    app.add_middleware(
        CORSMiddleware,
        allow_origins=cfg.cors_allowed_origins,
        allow_credentials=True,
        allow_methods=cfg.cors_allow_methods,
        allow_headers=cfg.cors_allow_headers,
    )

    v1_router = APIRouter(prefix="/api/v1")
    v1_router.include_router(health.router)
    v1_router.include_router(auth.router)
    v1_router.include_router(public.router)
    v1_router.include_router(admin_publication.router)
    v1_router.include_router(admin_review.router)
    if (
        cfg.enable_preview_mode
        and cfg.app_env.strip().lower() != "production"
        and bool((cfg.preview_database_url or "").strip())
    ):
        v1_router.include_router(preview.router)
    app.include_router(v1_router)
    return app


app = create_app()
