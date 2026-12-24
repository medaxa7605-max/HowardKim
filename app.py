"""STARK SOLUTIONS | GenRank-powered brand intelligence API.
GenRank credentials are server-side only. No fabricated/sample metrics are returned.
"""
import json, os, re, sqlite3, time
from contextlib import closing
from urllib.parse import urlencode
import httpx
from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from dotenv import load_dotenv

load_dotenv()
BASE = "https://www.genrank.com/api/v2"
KEY = os.getenv("GENRANK_API_KEY", "")
DB = os.getenv("STARK_CACHE_DB", "stark_cache.sqlite3")
TTL = max(60, min(int(os.getenv("STARK_CACHE_TTL", "3600")), 86400))
LANGUAGES = {"ko", "en", "ja"}
app = FastAPI(title="STARK SOLUTIONS | EARTH-1438", version="5.0.0",
              description="Unified hybrid AI workspace with evidence-led GenRank intelligence.")
app.mount("/static", StaticFiles(directory="static"), name="static")

def init_db():
    with closing(sqlite3.connect(DB)) as db:
        db.execute("""CREATE TABLE IF NOT EXISTS api_cache
          (cache_key TEXT PRIMARY KEY, payload TEXT NOT NULL, fetched_at INTEGER NOT NULL)""")
        db.commit()

def cache_get(key):
    with closing(sqlite3.connect(DB)) as db:
        row = db.execute("SELECT payload,fetched_at FROM api_cache WHERE cache_key=?", (key,)).fetchone()
    if row and int(time.time()) - row[1] < TTL:
        return json.loads(row[0])
    return None

def cache_put(key, payload):
    with closing(sqlite3.connect(DB)) as db:
        db.execute("INSERT OR REPLACE INTO api_cache VALUES(?,?,?)",
                   (key, json.dumps(payload, ensure_ascii=False), int(time.time())))
        db.commit()

def check_language(language):
    if language not in LANGUAGES:
        raise HTTPException(400, detail={"code":"INVALID_LANGUAGE","message":"language는 ko, en, ja 중 하나여야 합니다."})

def safe_segment(value, label):
    if not re.fullmatch(r"[A-Za-z0-9._-]{1,180}", value):
        raise HTTPException(400, detail={"code":"INVALID_IDENTIFIER","message":label+" 형식이 올바르지 않습니다."})
    return value

async def genrank(path, params):
    if not KEY:
        raise HTTPException(503, detail={"code":"GENRANK_KEY_MISSING",
          "message":"운영 서버에 GENRANK_API_KEY 비밀 환경 변수가 설정되지 않았습니다."})
    query = urlencode(params)
    cache_key = path + "?" + query
    cached = cache_get(cache_key)
    if cached is not None:
        return {**cached, "_cache":{"hit":True,"ttl_seconds":TTL}}
    try:
        async with httpx.AsyncClient(timeout=httpx.Timeout(20.0)) as client:
            response = await client.get(BASE + path, params=params,
                headers={"Authorization":"Bearer " + KEY, "Accept":"application/json"})
        if response.status_code >= 400:
            try:
                detail = response.json()
            except ValueError:
                detail = {"message":response.text[:300]}
            code = detail.get("code", "GENRANK_API_ERROR") if isinstance(detail, dict) else "GENRANK_API_ERROR"
            raise HTTPException(response.status_code, detail={"code":code,"upstream":detail})
        data = response.json()
        cache_put(cache_key, data)
        return {**data, "_cache":{"hit":False,"ttl_seconds":TTL,
                                  "stale_at":response.headers.get("X-GenRank-Stale")}}
    except httpx.TimeoutException:
        raise HTTPException(504, detail={"code":"GENRANK_TIMEOUT","message":"GenRank 응답 시간이 초과되었습니다. 잠시 후 다시 시도하세요."})
    except httpx.HTTPError as exc:
        raise HTTPException(502, detail={"code":"GENRANK_CONNECTION_ERROR","message":"GenRank 연결 오류: "+str(exc)})

@app.on_event("startup")
def startup():
    init_db()

@app.get("/")
def home():
    return FileResponse("static/v5.html")

@app.get("/brand-intelligence", include_in_schema=False)
def legacy_brand_intelligence():
    return FileResponse("static/index.html")

@app.get("/api/health")
def health():
    return {"status":"ok","service":"STARK SOLUTIONS","version":"5.0.0",
            "genrank_key_configured":bool(KEY),"source":"GenRank.com",
            "cache_ttl_seconds":TTL}

@app.get("/api/categories")
async def categories(language: str = "ko", q: str | None = None):
    check_language(language)
    params={"language":language}
    if q:
        if not 2 <= len(q) <= 100:
            raise HTTPException(400, detail={"code":"INVALID_QUERY","message":"검색어는 2~100자여야 합니다."})
        params["q"]=q
    return await genrank("/categories",params)

@app.get("/api/search")
async def search(q: str = Query(min_length=2,max_length=100), language: str = "ko"):
    check_language(language)
    q=q.strip()
    if not q:
        raise HTTPException(400, detail={"code":"EMPTY_QUERY","message":"브랜드명 또는 도메인을 입력하세요."})
    if " " not in q and "." in q:
        host=q.lower().removeprefix("https://").removeprefix("http://").split("/")[0]
        if not re.fullmatch(r"[a-z0-9.-]+\.[a-z]{2,}", host):
            raise HTTPException(400, detail={"code":"INVALID_DOMAIN","message":"도메인 형식이 올바르지 않습니다."})
        return await genrank("/entities/search",{"domain":host,"language":language,"limit":10})
    return await genrank("/entities/search",{"q":q,"language":language,"limit":10})

@app.get("/api/entity/{entity_id}/overview")
async def overview(entity_id: str, language: str = "ko"):
    check_language(language)
    safe_segment(entity_id,"브랜드 ID")
    return await genrank(f"/entities/{entity_id}/overview",{"language":language})

@app.get("/api/entity/{entity_id}/history")
async def entity_history(entity_id: str, language: str = "ko", weeks: int = Query(26,ge=1,le=104)):
    check_language(language); safe_segment(entity_id,"브랜드 ID")
    return await genrank(f"/entities/{entity_id}/history",{"language":language,"weeks":weeks})

@app.get("/api/entity/{entity_id}/graph")
async def entity_graph(entity_id: str, language: str = "ko"):
    check_language(language); safe_segment(entity_id,"브랜드 ID")
    return await genrank(f"/entities/{entity_id}/graph",{"language":language,"limit":30})

@app.get("/api/category/{key}/rankings")
async def rankings(key: str, language: str = "ko", week: str | None = None):
    check_language(language); safe_segment(key,"카테고리 키")
    params={"language":language,"limit":50}
    if week:
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}",week):
            raise HTTPException(400, detail={"code":"INVALID_WEEK","message":"week는 YYYY-MM-DD 형식이어야 합니다."})
        params["week"]=week
    return await genrank(f"/categories/{key}/rankings",params)

@app.get("/api/category/{key}/matrix")
async def matrix(key: str, language: str = "ko"):
    check_language(language); safe_segment(key,"카테고리 키")
    return await genrank(f"/categories/{key}/matrix",{"language":language,"limit":20})

@app.get("/api/category/{key}/graph")
async def category_graph(key: str, language: str = "ko"):
    check_language(language); safe_segment(key,"카테고리 키")
    return await genrank(f"/categories/{key}/graph",{"language":language,"nodes":30})

@app.get("/api/category/{key}/citations")
async def citations(key: str, language: str = "ko"):
    check_language(language); safe_segment(key,"카테고리 키")
    return await genrank(f"/categories/{key}/citations",{"language":language,"limit":30,"urls":3})

@app.get("/api/question/{slug}/results")
async def question_results(slug: str, language: str = "ko"):
    check_language(language); safe_segment(slug,"질문 슬러그")
    return await genrank(f"/questions/{slug}/results",{"language":language})

@app.get("/api/runs")
async def runs(language: str = "ko"):
    check_language(language)
    return await genrank("/runs",{"language":language,"weeks":6})

@app.get("/api/sources")
async def sources(language: str = "ko", week: str | None = None):
    check_language(language)
    params={"language":language,"limit":50}
    if week:
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}",week):
            raise HTTPException(400, detail={"code":"INVALID_WEEK","message":"week는 YYYY-MM-DD 형식이어야 합니다."})
        params["week"]=week
    return await genrank("/sources",params)

@app.get("/api/methodology")
async def methodology(language: str = "ko"):
    check_language(language)
    return await genrank("/methodology",{"language":language})
