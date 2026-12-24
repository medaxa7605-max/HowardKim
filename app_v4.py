"""STARK SOLUTIONS V4.0.0 ASGI entry point.
Keeps the existing V3 app intact and adds the V4 evidence comparison API.
"""
from app import app
from v4_routes import router

app.include_router(router)

@app.get("/api/v4/health")
def v4_health():
    return {
        "status": "ok",
        "service": "STARK SOLUTIONS",
        "version": "4.0.0",
        "feature": "evidence-based-brand-comparison"
    }
