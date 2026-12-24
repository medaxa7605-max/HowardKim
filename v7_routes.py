"""V7 research intelligence: user-scoped projects, experiments and lightweight knowledge graph."""
import json,secrets,time
from fastapi import APIRouter,Depends,HTTPException
from pydantic import BaseModel,Field
from sqlalchemy import text
from v51_routes import current_subject
from v52_routes import db_session

router=APIRouter()

def init_v7_db():
    with db_session() as conn:
        conn.execute(text("""CREATE TABLE IF NOT EXISTS v7_projects(
          id VARCHAR(48) PRIMARY KEY,subject VARCHAR(100) NOT NULL,name VARCHAR(160) NOT NULL,
          domain VARCHAR(100) NOT NULL,objective TEXT NOT NULL,status VARCHAR(24) NOT NULL,
          created_at BIGINT NOT NULL,updated_at BIGINT NOT NULL)"""))
        conn.execute(text("CREATE INDEX IF NOT EXISTS idx_v7_projects_subject ON v7_projects(subject,updated_at)"))
        conn.execute(text("""CREATE TABLE IF NOT EXISTS v7_experiments(
          id VARCHAR(48) PRIMARY KEY,subject VARCHAR(100) NOT NULL,project_id VARCHAR(48) NOT NULL,
          title VARCHAR(180) NOT NULL,hypothesis TEXT NOT NULL,method TEXT NOT NULL,
          result TEXT NOT NULL DEFAULT '',status VARCHAR(24) NOT NULL,created_at BIGINT NOT NULL,updated_at BIGINT NOT NULL)"""))
        conn.execute(text("CREATE INDEX IF NOT EXISTS idx_v7_experiments_project ON v7_experiments(subject,project_id,created_at)"))
        conn.execute(text("""CREATE TABLE IF NOT EXISTS v7_nodes(
          id VARCHAR(48) PRIMARY KEY,subject VARCHAR(100) NOT NULL,label VARCHAR(180) NOT NULL,
          node_type VARCHAR(40) NOT NULL,description TEXT NOT NULL DEFAULT '',created_at BIGINT NOT NULL)"""))
        conn.execute(text("CREATE INDEX IF NOT EXISTS idx_v7_nodes_subject ON v7_nodes(subject,label)"))
        conn.execute(text("""CREATE TABLE IF NOT EXISTS v7_edges(
          id VARCHAR(48) PRIMARY KEY,subject VARCHAR(100) NOT NULL,source_id VARCHAR(48) NOT NULL,
          target_id VARCHAR(48) NOT NULL,relation VARCHAR(60) NOT NULL,created_at BIGINT NOT NULL)"""))

class ProjectCreate(BaseModel):
    name:str=Field(min_length=2,max_length=160)
    domain:str=Field(default="general",max_length=100)
    objective:str=Field(min_length=5,max_length=5000)

class ExperimentCreate(BaseModel):
    title:str=Field(min_length=2,max_length=180)
    hypothesis:str=Field(min_length=5,max_length=5000)
    method:str=Field(min_length=5,max_length=8000)

class ExperimentResult(BaseModel):
    result:str=Field(min_length=1,max_length=8000)
    status:str=Field(default="completed",pattern="^(completed|inconclusive|failed)$")

class NodeCreate(BaseModel):
    label:str=Field(min_length=1,max_length=180)
    node_type:str=Field(default="concept",max_length=40)
    description:str=Field(default="",max_length=3000)

class EdgeCreate(BaseModel):
    source_id:str
    target_id:str
    relation:str=Field(min_length=1,max_length=60)

@router.post("/api/v7/research/projects")
def create_project(req:ProjectCreate,subject:str=Depends(current_subject)):
    now=int(time.time()); pid="prj_"+secrets.token_urlsafe(15)
    with db_session() as conn:
        conn.execute(text("INSERT INTO v7_projects(id,subject,name,domain,objective,status,created_at,updated_at) VALUES(:id,:s,:n,:d,:o,'active',:t,:t)"),
          {"id":pid,"s":subject,"n":req.name,"d":req.domain,"o":req.objective,"t":now})
    return {"id":pid,"status":"active","created_at":now}

@router.get("/api/v7/research/projects")
def list_projects(subject:str=Depends(current_subject)):
    with db_session() as conn:
        rows=conn.execute(text("SELECT * FROM v7_projects WHERE subject=:s ORDER BY updated_at DESC"),{"s":subject}).mappings().all()
    return {"items":[dict(x) for x in rows]}

@router.post("/api/v7/research/projects/{project_id}/experiments")
def create_experiment(project_id:str,req:ExperimentCreate,subject:str=Depends(current_subject)):
    eid="exp_"+secrets.token_urlsafe(15); now=int(time.time())
    with db_session() as conn:
        project=conn.execute(text("SELECT id FROM v7_projects WHERE id=:id AND subject=:s"),{"id":project_id,"s":subject}).first()
        if not project: raise HTTPException(404,detail={"code":"PROJECT_NOT_FOUND","message":"연구 프로젝트를 찾을 수 없습니다."})
        conn.execute(text("INSERT INTO v7_experiments(id,subject,project_id,title,hypothesis,method,status,created_at,updated_at) VALUES(:id,:s,:p,:t,:h,:m,'planned',:n,:n)"),
          {"id":eid,"s":subject,"p":project_id,"t":req.title,"h":req.hypothesis,"m":req.method,"n":now})
    return {"id":eid,"project_id":project_id,"status":"planned"}

@router.post("/api/v7/research/experiments/{experiment_id}/result")
def record_result(experiment_id:str,req:ExperimentResult,subject:str=Depends(current_subject)):
    now=int(time.time())
    with db_session() as conn:
        result=conn.execute(text("UPDATE v7_experiments SET result=:r,status=:st,updated_at=:n WHERE id=:id AND subject=:s"),
          {"r":req.result,"st":req.status,"n":now,"id":experiment_id,"s":subject})
        if result.rowcount==0: raise HTTPException(404,detail={"code":"EXPERIMENT_NOT_FOUND","message":"실험 기록을 찾을 수 없습니다."})
    return {"id":experiment_id,"status":req.status}

@router.get("/api/v7/research/projects/{project_id}/experiments")
def list_experiments(project_id:str,subject:str=Depends(current_subject)):
    with db_session() as conn:
        rows=conn.execute(text("SELECT * FROM v7_experiments WHERE project_id=:p AND subject=:s ORDER BY created_at"),{"p":project_id,"s":subject}).mappings().all()
    return {"items":[dict(x) for x in rows]}

@router.post("/api/v7/knowledge/nodes")
def create_node(req:NodeCreate,subject:str=Depends(current_subject)):
    nid="kn_"+secrets.token_urlsafe(15); now=int(time.time())
    with db_session() as conn:
        conn.execute(text("INSERT INTO v7_nodes(id,subject,label,node_type,description,created_at) VALUES(:id,:s,:l,:t,:d,:n)"),
          {"id":nid,"s":subject,"l":req.label,"t":req.node_type,"d":req.description,"n":now})
    return {"id":nid,"label":req.label}

@router.post("/api/v7/knowledge/edges")
def create_edge(req:EdgeCreate,subject:str=Depends(current_subject)):
    eid="ed_"+secrets.token_urlsafe(15); now=int(time.time())
    with db_session() as conn:
        ids=conn.execute(text("SELECT COUNT(*) FROM v7_nodes WHERE subject=:s AND id IN (:a,:b)"),{"s":subject,"a":req.source_id,"b":req.target_id}).scalar_one()
        if ids!=2: raise HTTPException(404,detail={"code":"NODE_NOT_FOUND","message":"동일 계정의 지식 노드 두 개가 필요합니다."})
        conn.execute(text("INSERT INTO v7_edges(id,subject,source_id,target_id,relation,created_at) VALUES(:id,:s,:a,:b,:r,:n)"),
          {"id":eid,"s":subject,"a":req.source_id,"b":req.target_id,"r":req.relation,"n":now})
    return {"id":eid,"status":"linked"}

@router.get("/api/v7/knowledge/graph")
def get_graph(q:str="",limit:int=100,subject:str=Depends(current_subject)):
    limit=max(1,min(limit,250))
    with db_session() as conn:
        if q:
            nodes=conn.execute(text("SELECT * FROM v7_nodes WHERE subject=:s AND (label LIKE :q OR description LIKE :q) ORDER BY created_at DESC LIMIT :n"),{"s":subject,"q":"%"+q[:120]+"%","n":limit}).mappings().all()
        else:
            nodes=conn.execute(text("SELECT * FROM v7_nodes WHERE subject=:s ORDER BY created_at DESC LIMIT :n"),{"s":subject,"n":limit}).mappings().all()
        ids=[x["id"] for x in nodes]
        edges=[]
        if ids:
            rows=conn.execute(text("SELECT * FROM v7_edges WHERE subject=:s ORDER BY created_at DESC LIMIT 500"),{"s":subject}).mappings().all()
            edges=[dict(x) for x in rows if x["source_id"] in ids and x["target_id"] in ids]
    return {"nodes":[dict(x) for x in nodes],"edges":edges}

@router.get("/api/v7/health")
def v7_health(subject:str=Depends(current_subject)):
    with db_session() as conn:
        projects=conn.execute(text("SELECT COUNT(*) FROM v7_projects WHERE subject=:s"),{"s":subject}).scalar_one()
        experiments=conn.execute(text("SELECT COUNT(*) FROM v7_experiments WHERE subject=:s"),{"s":subject}).scalar_one()
        nodes=conn.execute(text("SELECT COUNT(*) FROM v7_nodes WHERE subject=:s"),{"s":subject}).scalar_one()
        edges=conn.execute(text("SELECT COUNT(*) FROM v7_edges WHERE subject=:s"),{"s":subject}).scalar_one()
    return {"version":"7.0.0","status":"ready","counts":{"projects":projects,"experiments":experiments,"knowledge_nodes":nodes,"knowledge_edges":edges}}
