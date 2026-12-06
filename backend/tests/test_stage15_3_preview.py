"""Stage 15.3 unit and integration tests for isolated development preview mode."""

import os
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import text

from app.core.config import Settings, get_settings
from app.db.session import get_preview_db, get_preview_engine, get_preview_session_factory
from app.main import create_app


PREVIEW_DB_URL = "postgresql+psycopg://uniguide_app@127.0.0.1:55432/uniguide_preview_dev"
REAL_DB_URL = "postgresql+psycopg://uniguide_app@127.0.0.1:55432/uniguide_test_6b"


def test_preview_disabled_by_default():
    cfg = Settings(app_env="development", database_url=REAL_DB_URL)
    assert cfg.enable_preview_mode is False
    app = create_app(cfg)
    client = TestClient(app)
    r = client.get("/api/v1/preview/universities")
    assert r.status_code == 404


def test_preview_rejected_in_production():
    with pytest.raises(ValueError, match="ENABLE_PREVIEW_MODE"):
        Settings(
            app_env="production",
            jwt_secret_key="x" * 40,
            rate_limit_storage_url="redis://127.0.0.1:6379/0",
            enable_preview_mode=True,
        )
    with pytest.raises(ValueError, match="PREVIEW_DATABASE_URL"):
        Settings(
            app_env="production",
            jwt_secret_key="x" * 40,
            rate_limit_storage_url="redis://127.0.0.1:6379/0",
            preview_database_url=PREVIEW_DB_URL,
        )


def test_preview_api_full_dataset_and_public_isolation(monkeypatch):
    monkeypatch.setenv("APP_ENV", "development")
    monkeypatch.setenv("DATABASE_URL", REAL_DB_URL)
    monkeypatch.setenv("ENABLE_PREVIEW_MODE", "true")
    monkeypatch.setenv("PREVIEW_DATABASE_URL", PREVIEW_DB_URL)
    monkeypatch.setenv("RATE_LIMIT_ENABLED", "false")
    get_settings.cache_clear()
    get_preview_engine.cache_clear()
    get_preview_session_factory.cache_clear()

    try:
        cfg = get_settings()
        app = create_app(cfg)
        client = TestClient(app)

        # 1. Ordinary /public/* remains isolated and returns 0 draft records
        pub = client.get("/api/v1/public/universities")
        assert pub.status_code == 200
        assert pub.json()["total"] == 0
        assert pub.json()["items"] == []

        # 2. /preview/universities returns all 285 draft institutions
        prev = client.get("/api/v1/preview/universities?page_size=20")
        assert prev.status_code == 200
        body = prev.json()
        assert body["total"] == 285
        assert len(body["items"]) == 20

        # 3. Search & all 7 province filters
        q_res = client.get("/api/v1/preview/universities?q=Quaid-i-Azam")
        assert q_res.status_code == 200
        assert q_res.json()["total"] >= 1

        expected_provs = {
            "Punjab": 105,
            "Sindh": 83,
            "Khyber_Pakhtunkhwa": 47,
            "ICT": 27,
            "Balochistan": 12,
            "AJK": 9,
            "Gilgit_Baltistan": 2,
        }
        for prov, cnt in expected_provs.items():
            pr = client.get(f"/api/v1/preview/universities?province={prov}&page_size=1")
            assert pr.status_code == 200
            assert pr.json()["total"] == cnt

        # 4. University profile, programs, offerings, eligibility, accreditations, admissions, fees, scholarships
        prof = client.get("/api/v1/preview/universities/quaid-i-azam-university")
        assert prof.status_code == 200
        qau = prof.json()
        assert qau["institution_id"] == "6fcfc0cd-464a-5637-a069-263da43397ce"
        assert len(qau["campuses"]) >= 1

        progs = client.get("/api/v1/preview/programs?page_size=5")
        assert progs.status_code == 200
        assert progs.json()["total"] == 2621
        first_pid = progs.json()["items"][0]["program_id"]

        p_det = client.get(f"/api/v1/preview/programs/{first_pid}")
        assert p_det.status_code == 200
        p_elig = client.get(f"/api/v1/preview/programs/{first_pid}/eligibility")
        assert p_elig.status_code == 200

        assert client.get("/api/v1/preview/offerings?page_size=1").json()["total"] == 3152
        assert client.get("/api/v1/preview/accreditations?page_size=1").json()["total"] == 10788
        assert client.get("/api/v1/preview/admissions?scope=all&page_size=1").json()["total"] == 61
        assert client.get("/api/v1/preview/fees?scope=all&page_size=1").json()["total"] == 793
        assert client.get("/api/v1/preview/scholarships?page_size=1").json()["total"] == 226

        # 5. Compare 4 draft institutions via /preview/compare
        four_ids = [
            "6fcfc0cd-464a-5637-a069-263da43397ce",
            "76bece51-c043-553e-b3ee-8f94108c82fe",
            "113b2d5c-090e-55be-a086-86c09abe309a",
            "498df844-afa7-53a3-88f7-97c7976e9822",
        ]
        cmp_res = client.post("/api/v1/preview/compare", json={"institution_ids": four_ids})
        assert cmp_res.status_code == 200
        assert len(cmp_res.json()["institutions"]) == 4

        # 6. Verify preview DB session is strictly read-only (uniguide_public_ro)
        gen = get_preview_db()
        db = next(gen)
        try:
            with pytest.raises(Exception):
                db.execute(text("UPDATE institutions SET publication_state='published' WHERE 1=0"))
        finally:
            try:
                next(gen)
            except StopIteration:
                pass
    finally:
        get_settings.cache_clear()
        get_preview_engine.cache_clear()
        get_preview_session_factory.cache_clear()
