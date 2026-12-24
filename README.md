# STARK SOLUTIONS V5.0 — EARTH-1438

**V5.0.0 unified hybrid intelligence workspace** is the new application entry point. It preserves the V3 GenRank brand intelligence dashboard and V4 evidence comparison workflow.

- Main workspace: `/`
- Brand intelligence (V3): `/brand-intelligence`
- Evidence comparison (V4): `/compare`
- V5 agent registry: `GET /api/v5/agents`
- V5 health: `GET /api/v5/health`
- V5 hybrid chat: `POST /api/v5/chat` (disabled by default until access controls are configured)
- Development details: [docs/STARK_SOLUTIONS_V5.0.0.md](docs/STARK_SOLUTIONS_V5.0.0.md)

## Hybrid AI configuration

Cloud (OpenAI-compatible):
- `STARK_CLOUD_BASE_URL`
- `STARK_CLOUD_API_KEY`
- `STARK_CLOUD_MODEL`

Local (Ollama):
- `STARK_LOCAL_BASE_URL`
- `STARK_LOCAL_MODEL`

Optional:
- `STARK_DEFAULT_PROVIDER=auto|cloud|local`
- `STARK_CHAT_ENABLED=false` (keep disabled on a public unauthenticated deployment)

Do not commit API keys. A local Ollama server on a Windows PC is not automatically reachable from Render. Use a secure private tunnel/desktop bridge or run the backend locally.

The 14 specialist names currently select role-specific system prompts through a shared provider gateway; they are not 14 separate autonomous model instances. Desktop control, arbitrary tool execution, long-term cross-device memory, and authenticated user accounts are not included in this initial V5 release.

## Deployment

Render Blueprint starts `uvicorn app_v5:app --host 0.0.0.0 --port $PORT`. Configure `GENRANK_API_KEY` to preserve live GenRank analytics. Configure cloud/local model environment variables to connect an AI provider. Keep `STARK_CHAT_ENABLED=false` until authentication, rate limiting, and spending limits are implemented.

The existing `dualbirch8.chatgpt.site` URL is a separate hosted ChatGPT website. This repository cannot update that hosting surface automatically. Keeping the exact URL requires an integration or source-replacement capability from that host; otherwise the V5 backend deploys to the Render service URL.

---

# STARK SOLUTIONS V3.0 — EARTH-1438

**제품 정의:** 브랜드·마케팅 담당자가 주간 점검에서 GenRank.com 실측 데이터를 사용해 AI 검색 내 브랜드 가시성, 질문별 공백, 카테고리 내 위치와 인용 출처를 파악하고 다음 콘텐츠·출처 개선 작업을 결정하는 브랜드 인텔리전스 플랫폼.

- 공식 프런트엔드 주소(사용자 제공): https://stark-solutions-1438.dualbirch8.chatgpt.site/
- GitHub: https://github.com/medaxa7605-max/HowardKim
- 데이터 출처: https://www.genrank.com/data
- 공식 API 명세: https://www.genrank.com/data/api
- OpenAPI: https://www.genrank.com/api/v2/docs
- API 키 발급: https://www.genrank.com/api-key

## 심사 피드백 대응

| 심사 조건 | V3.0 구현 |
|---|---|
| 독창성 | 범용 비서 모음이 아닌, AI 검색 가시성 → 질문별 공백 → 출처 검증 → 실행 체크리스트의 단일 워크플로 |
| 데이터의 새 쓰임 | GenRank 4주 언급률, 카테고리 순위, 모델별 언급, 동시 언급, 인용 출처를 결합 |
| 사용자와 문제 | 주간 마케팅 회의 전 브랜드 가시성을 점검하는 브랜드·마케팅 담당자 |
| 핵심 기능 | 브랜드명/도메인 검색, 질문별 진단, 분석 링크 공유, CSV 내보내기, 다음 행동 체크리스트 |
| 디자인 | 모바일 우선, 정보 밀도·타이포그래피·표 중심의 다크 리서치 인터페이스 |
| 검색 노출 | title, description, OG metadata, social preview asset, query 기반 공유 URL |
| GenRank 연결 | 서버 측 API 프록시, 측정 주차, GenRank 출처 링크, 개별 질문 raw API 링크 |
| 안정성 | 서버 비밀키, 입력 검증, SQLite TTL 캐시, 오류 코드, API 테스트 |

## 실제 GenRank API v2 경로

Base URL: `https://www.genrank.com/api/v2`

| STARK API | GenRank 원본 API |
|---|---|
| GET /api/categories | GET /categories |
| GET /api/search | GET /entities/search (q 또는 domain) |
| GET /api/entity/{id}/overview | GET /entities/{id}/overview |
| GET /api/entity/{id}/history | GET /entities/{id}/history |
| GET /api/entity/{id}/graph | GET /entities/{id}/graph |
| GET /api/category/{key}/rankings | GET /categories/{key}/rankings |
| GET /api/category/{key}/matrix | GET /categories/{key}/matrix |
| GET /api/category/{key}/graph | GET /categories/{key}/graph |
| GET /api/category/{key}/citations | GET /categories/{key}/citations |
| GET /api/question/{slug}/results | GET /questions/{slug}/results |
| GET /api/runs | GET /runs |
| GET /api/sources | GET /sources |
| GET /api/methodology | GET /methodology |

모든 upstream 요청은 `Authorization: Bearer <GENRANK_API_KEY>` 및 language 파라미터를 사용합니다. 키는 브라우저에 전달하지 않습니다.

## 로컬 실행 (Windows PowerShell)

Python 3.11+ 설치 후:

```powershell
py -3.11 -m venv .venv
.\\.venv\\Scripts\\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

`.env`에 본인이 발급한 실제 키를 입력합니다.

```dotenv
GENRANK_API_KEY=grk_실제_발급_키
STARK_CACHE_TTL=3600
```

```powershell
uvicorn app:app --host 127.0.0.1 --port 8000
```

브라우저에서 http://127.0.0.1:8000 을 엽니다.

## 배포

저장소에는 Render Blueprint(`render.yaml`)가 포함되어 있습니다.

1. Render에서 이 GitHub 저장소를 새 Web Service로 연결합니다.
2. 환경 변수/Secret에 `GENRANK_API_KEY`를 직접 등록합니다. 키를 채팅, 소스코드, 커밋에 붙여 넣지 마세요.
3. 빌드 명령은 `pip install -r requirements.txt`, 시작 명령은 `uvicorn app:app --host 0.0.0.0 --port $PORT`입니다.
4. 배포 후 `/api/health`에서 `genrank_key_configured: true`인지 확인합니다.
5. 실제 브랜드를 검색해 결과·원자료 링크·오류 처리를 확인합니다.

기존 `dualbirch8.chatgpt.site`는 사용자가 제공한 별도 사이트 주소입니다. 이 GitHub 저장소의 FastAPI 백엔드가 그 주소에 자동 배포되거나 연결된다고 가정하지 않습니다. 실제 서비스로 제출하려면 해당 도메인/프런트엔드가 새 백엔드 URL을 호출하도록 연결하거나, Render가 제공하는 동일 출처 웹 URL을 공식 시연 주소로 사용해야 합니다.

## 데이터 해석 원칙

- 한국어 `ko`, 북미 영어 `en`, 일본어 `ja` 지수를 혼합하지 않습니다.
- GenRank 점수와 순위는 같은 카테고리 안에서 비교합니다. 카테고리 간 점수 비교는 하지 않습니다.
- 언급률은 API 응답의 `inclusion_rate_4w`를 표시하고, mentions/trials 표본 수를 함께 제공합니다.
- 모델별 언급률은 해당 모델의 `mentions / trials`로 계산합니다.
- 동시 언급은 직접 경쟁, 추천 우위 또는 인과관계가 아닙니다.
- 주차와 방법론 버전을 함께 확인하고, /runs에서 완료된 측정인지 확인합니다.
- 데이터가 없으면 0으로 꾸미지 않고 '자료 없음'으로 표시합니다.
- 데이터 출처는 GenRank.com으로 명시하고 원자료 링크를 제공합니다.

## 실행 가능한 다음 행동

분석 결과는 낮은 언급률의 질문, 표본 부족, 공식 사이트 인용 상태를 바탕으로 검토 체크리스트를 제안합니다. 이는 데이터 기반 점검 우선순위이며, 매출 상승이나 AI 추천 개선을 보장하는 인과적 처방이 아닙니다.

## 보안 및 한도

- API 키는 호스팅 Secret 또는 로컬 `.env`에만 저장합니다. 실제 키는 Git에 커밋하지 않습니다.
- 개인 API 키의 호출 한도는 GenRank 문서에 명시된 분당 10회, 하루 100회, 월 1,000회를 준수합니다.
- 429 응답을 우회하지 않습니다.
- SQLite 캐시 TTL 기본값은 1시간입니다. 호스팅 파일시스템이 휘발성이면 재시작 시 캐시가 사라질 수 있습니다.
- 공개 서비스에 배포할 경우 운영자 전용 캐시 삭제 기능은 공개하지 마세요.

## 테스트

```powershell
python -m unittest discover -s tests -v
```

테스트는 API 키가 없을 때 실데이터를 위조하지 않고 명시적 오류를 반환하는지, 언어 검증과 입력 검증이 동작하는지 확인합니다. 외부 GenRank API 실호출과 운영 환경의 키 권한은 실제 배포 후 별도 확인해야 합니다.

## 상태 및 미완료 사항

V3.0 코드와 UI는 GitHub에 반영할 수 있지만, 아래 항목은 실제 운영 검증 전까지 완료로 주장하지 않습니다.

- GenRank API 키를 운영 호스팅 Secret에 등록했는지
- Render 등 ASGI 백엔드가 실제 배포됐는지
- 기존 dualbirch8.chatgpt.site와 새 백엔드가 연결됐는지
- API 실데이터를 사용한 실제 모바일 QA 및 시연 촬영
- 검색엔진의 실제 색인 및 소셜 미리보기 수집 확인

**출처:** GenRank.com API v2 문서 및 데이터 이용 안내.

## DOOM SOLUTIONS — EARTH-828

A separate strategic research and engineering assistant profile is included in this repository.

- Project website (provided): https://doom-solutions-828.dualbirch8.chatgpt.site/
- Assistant module: `agents/doom.py`
- Architecture and integration notes: `docs/DOOM_SOLUTIONS_828.md`
- Project identity: DOOM SOLUTIONS / EARTH-828 / v1.0.0

The module is provider-agnostic. Configure a model adapter separately; no API
credentials or endpoints are embedded in source. The supplied website has not
been verified as connected to this repository or deployed from this branch.


## V4.0.0 — Evidence Comparison

V4 adds a second workflow without removing the original V3 brand visibility dashboard.

- Comparison page: `/compare`
- Comparison API: `GET /api/compare?left_id={id}&right_id={id}&language=ko|en|ja`
- The comparison intersects only identical question slugs and model IDs.
- Every displayed rate includes its sample counts (`mentions/trials`).
- Missing samples are excluded rather than shown as zero.
- Differences are descriptive observations, not causal explanations or quality rankings.

### V4 deployment

The Render Blueprint now starts `uvicorn app_v4:app --host 0.0.0.0 --port $PORT`. The V4 entry point imports and preserves the existing application, then registers the comparison API and page. Configure `GENRANK_API_KEY` as a server-side secret before live testing.

Run tests:

```powershell
python -m unittest discover -s tests -v
```

See [V4 development notes](docs/STARK_SOLUTIONS_V4.0.0.md).


# STARK SOLUTIONS V5.1.0 — ALL-IN-ONE UNIFIED

V5.1 adds authenticated user-scoped memory, specialist-agent delegation, an approval queue, audit events, and browser speech input while preserving V3/V4.

- Unified web workspace: `/`
- V3 brand intelligence: `/brand-intelligence`
- V4 comparison: `/compare`
- V5.1 session: `POST /api/v51/session`
- V5.1 memory: `/api/v51/memory`
- V5.1 multi-agent orchestration: `POST /api/v51/orchestrate`
- V5.1 approval queue: `/api/v51/actions`
- V5.1 audit: `/api/v51/audit`
- V5.1 specification: [docs/STARK_SOLUTIONS_V5.1.0.md](docs/STARK_SOLUTIONS_V5.1.0.md)

### Additional V5.1 secrets
Configure `STARK_AUTH_BOOTSTRAP_KEY` and an independent `STARK_AUTH_SIGNING_SECRET` (at least 32 random characters) as server secrets. Configure `STARK_V51_DB` to a persistent storage path for durable memory. Keep `STARK_CHAT_ENABLED=false` until authenticated ingress, rate limiting, quotas and provider spend controls are configured.

SQLite storage on an ephemeral Render filesystem is not durable. The current Windows bridge API is an approval queue only; no arbitrary command execution or PC control is enabled. A signed local companion is a separate next phase.


## STARK SOLUTIONS V5.2 — Persistent Intelligence
- Unified V5.2 console: `/v52`
- PostgreSQL-backed persistent memory: `/api/v52/memory`
- Memory retrieval/export: `GET /api/v52/memory?q=...`, `GET /api/v52/memory/export`
- Parallel specialist agents: `POST /api/v52/orchestrate`
- Persistent task history: `GET /api/v52/tasks`
- Health: `GET /api/v52/health`
- Offline Windows voice companion: `stark_voice.py` (optional packages in `voice-requirements.txt`)
- Release notes: [docs/STARK_SOLUTIONS_V5.2.0.md](docs/STARK_SOLUTIONS_V5.2.0.md)

For durable hosted memory, provision PostgreSQL and set `STARK_V52_DATABASE_URL` in the host secret manager. Without it, V5.2 uses a local SQLite development database, which is not durable on ephemeral hosting. Keep `STARK_CHAT_ENABLED=false` until authentication and provider spending controls are reviewed.


## STARK SOLUTIONS V5.3–V8.0
The cumulative V5.3–V8.0 implementation adds:
- V5.3: user-scoped device registration/revocation, one-time device secrets, signed HMAC heartbeat and nonce replay protection.
- V6.0: Windows desktop capability manifest and approval-queue actions, retaining the local confirmation policy.
- V7.0: research projects, hypothesis/method/outcome records, and user-scoped knowledge graph nodes/edges.
- V8.0: unified web console at / and /v8, persistent multi-step agent workflows, and run history.
- Legacy workspaces remain available at /v5 and /v52.

See docs/STARK_SOLUTIONS_V5.3_TO_V8.0.md for architecture, APIs, deployment requirements and known limitations.

### Automated Render deployment

The GitHub Actions CI workflow now supports an optional Render deploy hook after compilation and unit tests pass. To activate it, add a Render Deploy Hook URL as the GitHub Actions repository secret `RENDER_DEPLOY_HOOK_URL`. Until that secret exists, CI reports deployment as skipped and does not expose or fabricate a production deployment. The Render service must already be linked to this repository and configured with the Blueprint in `render.yaml`. Keep `STARK_CHAT_ENABLED=false` until production authentication, rate limits and provider spending controls are verified.
