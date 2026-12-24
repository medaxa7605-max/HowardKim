"""STARK SOLUTIONS V5.0 ASGI entry point.

Reuses the V3 GenRank API and V4 comparison routes. Adds a provider-agnostic,
server-side hybrid chat endpoint. No user message is persisted by this module.
"""
import os
from fastapi import FastAPI
from fastapi.responses import FileResponse
from app import app
from v4_routes import router as v4_router
from v5_routes import router as v5_router

# Existing routes remain registered; V5 adds the new control surface.
app.include_router(v4_router)
app.include_router(v5_router)

@app.get("/api/v5/health")
async def v5_health():
    from v5_routes import provider_status
    return {"status":"ok","service":"STARK SOLUTIONS","version":"5.0.0",
            "providers":provider_status()}

@app.get("/api/v5/agents")
async def v5_agents():
    from v5_routes import AGENTS
    return {"agents":[{"id":k,"name":v["name"],"role":v["role"]} for k,v in AGENTS.items()]}

@app.get("/brand-intelligence", include_in_schema=False)
async def brand_intelligence():
    return FileResponse("static/index.html")

@app.get("/v4/compare", include_in_schema=False)
async def v4_comparison_legacy():
    return FileResponse("static/compare.html")
