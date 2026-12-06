"""Development preview read-only endpoints backed strictly by isolated preview_* views under uniguide_public_ro."""

from app.api.v1.public import build_public_router
from app.db.session import get_preview_db

router = build_public_router(
    prefix="/preview",
    get_db_dep=get_preview_db,
    view_prefix="preview_",
    tags=["preview-read"],
)
