"""STARK SOLUTIONS V5.0.0 ASGI entry point."""
from fastapi.responses import FileResponse
from app import app
from v4_routes import router as v4_router
from v5_routes import router as v5_router, provider_status, AGENTS

app.include_router(v4_router)
app.include_router(v5_router)

@app.get("/", include_in_schema=False)
async def v5_home():
    return FileResponse("static/v5.html")

@app.get("/brand-intelligence", include_in_schema=False)
async def brand_intelligence():
    return FileResponse("static/index.html")

@app.get("/compare", include_in_schema=False)
async def comparison_page():
    return FileResponse("static/compare.html")

@app.get("/api/v5/health")
async def v5_health():
    return {"status":"ok","service":"STARK SOLUTIONS","version":"5.0.0",
            "providers":provider_status()}

@app.get("/api/v5/agents")
async def v5_agents():
    return {"agents":[{"id":k,"name":v["name"],"role":v["role"]} for k,v in AGENTS.items()]}
