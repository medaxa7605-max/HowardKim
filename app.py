"""STARK SOLUTIONS | GenRank-powered brand intelligence API.
GenRank credentials are server-side only. No fabricated/sample metrics are returned.
"""
import json, os, sqlite3, time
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
TTL = int(os.getenv("STARK_CACHE_TTL", "3600"))
app = FastAPI(title="STARK SOLUTIONS | EARTH-1438", version="2.1.0",
              description="Evidence-led brand intelligence powered by GenRank.com data.")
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

async def genrank(path, params):
    if not KEY:
        raise HTTPException(503, detail={"code":"GENRANK_KEY_MISSING",
          "message":"서버에 GENRANK_API_KEY가 설정되지 않았습니다. .env에 키를 등록하세요."})
    query = urlencode(params)
    cache_key = path + "?" + query
    cached = cache_get(cache_key)
    if cached is not None:
        return {**cached, "_cache":{"hit":True}}
    try:
        async with httpx.AsyncClient(timeout=httpx.Timeout(18.0)) as client:
            response = await client.get(BASE + path, params=params,
                headers={"Authorization":"Bearer " + KEY, "Accept":"application/json"})
        if response.status_code >= 400:
            try: detail = response.json()
            except ValueError: detail = {"message":response.text[:300]}
            raise HTTPException(response.status_code, detail={"code":"GENRANK_API_ERROR","upstream":detail})
        data = response.json()
        cache_put(cache_key, data)
        return {**data, "_cache":{"hit":False}}
    except httpx.TimeoutException:
        raise HTTPException(504, detail={"code":"GENRANK_TIMEOUT","message":"GenRank 응답 시간이 초과되었습니다. 잠시 후 다시 시도하세요."})
    except httpx.HTTPError as exc:
        raise HTTPException(502, detail={"code":"GENRANK_CONNECTION_ERROR","message":str(exc)})

@app.on_event("startup")
def startup(): init_db()

@app.get("/")
def home(): return FileResponse("static/index.html")

@app.get("/api/health")
def health():
    return {"status":"ok","service":"STARK SOLUTIONS","version":"2.1.0",
            "genrank_key_configured":bool(KEY),"source":"GenRank.com"}

@app.get("/api/categories")
async def categories(language: str = "ko", q: str | None = None):
    if language not in ("ko","en","ja"): raise HTTPException(400,"language must be ko, en, or ja")
    params={"language":language}
    if q: params["q"]=q
    return await genrank("/categories",params)

@app.get("/api/search")
async def search(q: str = Query(min_length=2,max_length=100), language: str = "ko"):
    if language not in ("ko","en","ja"): raise HTTPException(400,"Unsupported language")
    return await genrank("/entities/search",{"q":q,"language":language,"limit":10})

@app.get("/api/entity/{entity_id}/overview")
async def overview(entity_id: str, language: str = "ko"):
    if language not in ("ko","en","ja"): raise HTTPException(400,"Unsupported language")
    return await genrank(f"/entities/{entity_id}/overview",{"language":language})

@app.get("/api/entity/{entity_id}/graph")
async def entity_graph(entity_id: str, language: str = "ko"):
    return await genrank(f"/entities/{entity_id}/graph",{"language":language,"limit":30})

@app.get("/api/category/{key}/rankings")
async def rankings(key: str, language: str = "ko", week: str | None = None):
    params={"language":language,"limit":50}
    if week: params["week"]=week
    return await genrank(f"/categories/{key}/rankings",params)

@app.get("/api/category/{key}/matrix")
async def matrix(key: str, language: str = "ko"):
    return await genrank(f"/categories/{key}/matrix",{"language":language,"limit":20})

@app.get("/api/category/{key}/graph")
async def category_graph(key: str, language: str = "ko"):
    return await genrank(f"/categories/{key}/graph",{"language":language,"nodes":30})

@app.get("/api/category/{key}/citations")
async def citations(key: str, language: str = "ko"):
    return await genrank(f"/categories/{key}/citations",{"language":language,"limit":30,"urls":3})

@app.get("/api/question/{slug}/results")
async def question_results(slug: str, language: str = "ko"):
    return await genrank(f"/questions/{slug}/results",{"language":language})

@app.get("/api/runs")
async def runs(language: str = "ko"):
    return await genrank("/runs",{"language":language,"weeks":6})

@app.post("/api/cache/refresh")
def refresh_cache():
    with closing(sqlite3.connect(DB)) as db:
        count=db.execute("SELECT COUNT(*) FROM api_cache").fetchone()[0]
        db.execute("DELETE FROM api_cache"); db.commit()
    return {"cleared":count,"message":"캐시를 비웠습니다. 다음 요청에서 최신 GenRank 데이터를 다시 읽습니다."}
