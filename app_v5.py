"""STARK SOLUTIONS V8.0.0 unified ASGI entry point; V3-V7 routes retained."""
from fastapi.responses import FileResponse
from app import app
from v4_routes import router as v4_router
from v5_routes import router as v5_router, provider_status, AGENTS
from v51_routes import router as v51_router, init_v51_db
from v52_routes import router as v52_router, init_v52_db
from v53_routes import router as v53_router, init_v53_db
from v6_routes import router as v6_router
from v7_routes import router as v7_router, init_v7_db
from v8_routes import router as v8_router, init_v8_db

app.include_router(v4_router)
app.include_router(v5_router)
app.include_router(v51_router)
app.include_router(v52_router)
app.include_router(v53_router)
app.include_router(v6_router)
app.include_router(v7_router)
app.include_router(v8_router)

@app.on_event("startup")
def startup_stark():
    init_v51_db()
    init_v52_db()
    init_v53_db()
    init_v7_db()
    init_v8_db()

@app.get("/", include_in_schema=False)
async def v5_home():
    return FileResponse("static/v8.html")

@app.get("/v5", include_in_schema=False)
async def v5_legacy_home():
    return FileResponse("static/v5.html")

@app.get("/v52", include_in_schema=False)
async def v52_home():
    return FileResponse("static/v52.html")

@app.get("/v8", include_in_schema=False)
async def v8_home():
    return FileResponse("static/v8.html")

@app.get("/brand-intelligence", include_in_schema=False)
async def brand_intelligence():
    return FileResponse("static/index.html")

@app.get("/compare", include_in_schema=False)
async def comparison_page():
    return FileResponse("static/compare.html")

@app.get("/api/v5/health")
async def v5_health():
    return {"status":"ok","service":"STARK SOLUTIONS","version":"8.0.0",
            "providers":provider_status(),
            "modules":{"multi_agent":True,"scoped_memory":True,"approval_queue":True,"persistent_memory":True,"parallel_agents":True,"device_security":True,"windows_desktop_policy":True,"research_knowledge_graph":True,"workflow_engine":True,
                       "windows_bridge":"allowlisted local companion; local confirmation required"}}

@app.get("/api/v5/agents")
async def v5_agents():
    return {"agents":[{"id":k,"name":v["name"],"role":v["role"]} for k,v in AGENTS.items()]}
