# STARK SOLUTIONS V2.1 — EARTH-1438

**제품 정의:** GenRank.com의 실제 측정 데이터를 읽어 AI 브랜드 가시성, 카테고리 순위, 경쟁 브랜드 동시 언급, 모델별 언급 편차와 인용 출처를 분석하고 실행 과제를 제안하는 브랜드 인텔리전스 도구.

- 공식 사이트(기존 프런트엔드 주소): https://stark-solutions-1438.dualbirch8.chatgpt.site/
- GitHub: https://github.com/medaxa7605-max/HowardKim
- 데이터 출처: https://www.genrank.com/data
- API 문서: https://www.genrank.com/data/api
- API v2 원문: https://www.genrank.com/api/v2/docs.md
- API 키 발급: https://www.genrank.com/api-key

## 이번 예선 피드백 반영
1. GenRank.com API v2를 서버에서 직접 호출합니다. 프런트엔드에 키를 넣지 않습니다.
2. 브랜드 검색 후 4주 언급률·측정 표본·카테고리 순위·동시 언급·출처·AI 모델별 편차를 보여줍니다.
3. 결과 수치에서 계산한 관찰과 후속 작업을 제안하며 인과관계를 단정하지 않습니다.
4. 측정 주차, 표본 수, GenRank.com 원본 링크 및 출처 표기를 제공합니다.
5. 빈 결과, 키 누락, API 오류, 타임아웃, 속도 제한을 구분합니다.
6. SQLite 응답 캐시(기본 1시간)로 반복 호출을 줄입니다.

## 기술 구조
- Python 3.11+, FastAPI, Uvicorn, httpx, SQLite
- 반응형 HTML/CSS/JavaScript UI
- 서버 환경 변수로 API 키 관리

## 로컬 실행 (Windows PowerShell)
```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```
`.env` 파일에 본인이 발급한 실제 키를 입력합니다.
```dotenv
GENRANK_API_KEY=grk_실제_발급_키
STARK_CACHE_TTL=3600
```
```powershell
uvicorn app:app --host 127.0.0.1 --port 8000
```
브라우저에서 http://127.0.0.1:8000 을 엽니다.

## GenRank API 경로 매핑
| STARK 경로 | GenRank.com API v2 원본 |
|---|---|
| GET /api/categories | GET /categories |
| GET /api/search | GET /entities/search |
| GET /api/entity/{id}/overview | GET /entities/{id}/overview |
| GET /api/entity/{id}/graph | GET /entities/{id}/graph |
| GET /api/category/{key}/rankings | GET /categories/{key}/rankings |
| GET /api/category/{key}/matrix | GET /categories/{key}/matrix |
| GET /api/category/{key}/graph | GET /categories/{key}/graph |
| GET /api/category/{key}/citations | GET /categories/{key}/citations |
| GET /api/question/{slug}/results | GET /questions/{slug}/results |
| GET /api/runs | GET /runs |
| POST /api/cache/refresh | 로컬 캐시 삭제 후 원본 재조회 |

## 데이터 해석 원칙
- 한국어 ko, 북미 영어 en, 일본어 ja 인덱스를 혼합하지 않습니다.
- 순위와 점수는 같은 카테고리 및 같은 에디션 안에서 비교합니다.
- 언급률과 표본 수를 함께 표시하고, 데이터가 없으면 0으로 꾸미지 않습니다.
- 모델별 언급률은 mentions/trials로 계산하며 표본 차이를 고려합니다.
- 함께 언급된 브랜드는 동시 언급일 뿐 직접 경쟁이나 추천 우위를 뜻하지 않습니다.
- /runs에서 해당 주차가 completed인지 확인합니다.
- 데이터 옆에 **출처: GenRank.com** 및 공식 원본 링크를 제공합니다.

## 보안 및 한도
- 실제 키는 .env 또는 호스팅 비밀 변수에만 보관하며 커밋하지 않습니다.
- 개인 발급 키 기본 한도는 분당 10회, 하루 100회, 월 1,000회입니다.
- API는 서버 측에서만 호출합니다. 브라우저에 키를 노출하지 않습니다.
- 429 응답과 Retry-After를 준수하며 개인 키를 공유하거나 한도를 우회하지 않습니다.
- 캐시는 기본 1시간입니다. 새 측정 주차가 완료된 후 캐시를 갱신하세요.

## 배포
Procfile을 포함합니다. Python ASGI 호스팅에 저장소를 연결하고 GENRANK_API_KEY를 비밀 환경 변수로 등록하세요. 정적 호스팅만으로는 FastAPI 백엔드를 실행할 수 없습니다. 기존 dualbirch8.chatgpt.site의 배포 설정은 이 저장소에서 변경할 수 없으므로 별도 백엔드 배포 및 도메인 연결이 필요합니다.

## 미완료 / 제출 전 확인
GenRank API 키 등록, 실제 계정 데이터 검증, 운영 서버 배포, 모바일 QA, 자동 주간 갱신, 새 시연 영상 촬영은 아직 완료되지 않았습니다. 현재 커밋은 연동 코드와 1차 분석 UI입니다. 실제 키로 검증한 후 재제출하세요.