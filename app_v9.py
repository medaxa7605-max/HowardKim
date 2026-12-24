"""STARK UNIFIED AI V9.0 — clean modular ASGI entry point.

Legacy V3–V8 application is retained under /legacy for rollback and parity checks.
New V9 APIs are mounted at /api/v9. Chat is disabled unless explicitly configured
with both STARK_V9_CHAT_ENABLED=true and STARK_V9_API_KEY.
"""
from pathlib import Path
from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from stark_v9.api import router as v9_router

BASE_DIR = Path(__file__).resolve().parent
app = FastAPI(
    title="STARK UNIFIED AI",
    version="9.0.0",
    description="Modular multi-agent research and engineering assistant platform.",
    docs_url="/api/v9/docs",
    redoc_url="/api/v9/redoc",
)

app.include_router(v9_router)

@app.get("/api/v9/health", tags=["system"])
async def health():
    from stark_v9.providers import provider_status
    return {
        "status": "ok",
        "service": "STARK UNIFIED AI",
        "version": "9.0.0",
        "architecture": "modular-multi-agent",
        "agents": 18,
        "providers": provider_status(),
        "chat_enabled": __import__("os").getenv("STARK_V9_CHAT_ENABLED", "false").lower() == "true",
        "legacy_application": "/legacy",
    }

@app.get("/", include_in_schema=False)
async def home():
    return FileResponse(BASE_DIR / "static" / "v9.html")

@app.get("/favicon.ico", include_in_schema=False)
async def favicon():
    return FileResponse(BASE_DIR / "static" / "og.svg", media_type="image/svg+xml")

# Keep the previous application and its V3–V8 APIs reachable during migration.
try:
    from app_v5 import app as legacy_app
    app.mount("/legacy", legacy_app)
except Exception as exc:  # startup must remain diagnosable if a legacy dependency breaks
    @app.get("/api/v9/legacy-status", tags=["system"])
    async def legacy_status():
        return {"mounted": False, "reason": type(exc).__name__}
