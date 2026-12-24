"""STARK SOLUTIONS V5.1.0 ASGI entry point; V3 and V4 routes retained."""
from fastapi.responses import FileResponse
from app import app
from v4_routes import router as v4_router
from v5_routes import router as v5_router, provider_status, AGENTS
from v51_routes import router as v51_router, init_v51_db\nfrom v52_routes import router as v52_router, init_v52_db

app.include_router(v4_router)
app.include_router(v5_router)
app.include_router(v51_router)\napp.include_router(v52_router)

@app.on_event("startup")
def startup_v51():
    init_v51_db()\n    init_v52_db()

@app.get("/", include_in_schema=False)
async def v5_home():
    return FileResponse("static/v5.html")

@app.get("/v52", include_in_schema=False)\nasync def v52_home():\n    return FileResponse("static/v52.html")\n\n@app.get("/brand-intelligence", include_in_schema=False)
async def brand_intelligence():
    return FileResponse("static/index.html")

@app.get("/compare", include_in_schema=False)
async def comparison_page():
    return FileResponse("static/compare.html")

@app.get("/api/v5/health")
async def v5_health():
    return {"status":"ok","service":"STARK SOLUTIONS","version":"5.2.0",
            "providers":provider_status(),
            "modules":{"multi_agent":True,"scoped_memory":True,"approval_queue":True,"persistent_memory":True,"parallel_agents":True,"persistent_memory":True,"parallel_agents":True,
                       "windows_bridge":"approval queue only; local companion not yet installed"}}

@app.get("/api/v5/agents")
async def v5_agents():
    return {"agents":[{"id":k,"name":v["name"],"role":v["role"]} for k,v in AGENTS.items()]}
