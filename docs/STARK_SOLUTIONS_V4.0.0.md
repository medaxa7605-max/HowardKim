# STARK SOLUTIONS V4.0.0 — Incremental Upgrade

## Scope
V4 adds an evidence-based comparison workflow without deleting or replacing the existing V3 dashboard.

## Delivered in this branch
- `app_v4.py`: ASGI entry point that reuses the existing FastAPI application.
- `v4_routes.py`: `GET /api/compare`, comparing two entities from the same GenRank language index.
- `static/compare.html`: responsive comparison interface at `/compare`.
- Same-question and same-model matching only; rates are computed as mentions / trials.
- Sample counts are shown beside every rate. Missing comparisons remain missing, never coerced to zero.
- Explicit caveat: observed association only; no causal claim or recommendation-quality inference.

## Deploy
1. Configure `GENRANK_API_KEY` as a server-side secret.
2. Install dependencies from the existing `requirements.txt`.
3. Change the ASGI start command to `uvicorn app_v4:app --host 0.0.0.0 --port $PORT`.
4. Open `/api/v4/health`, then `/compare`.
5. Run the existing unit tests and verify two real brands in each language index.

## API contract
`GET /api/compare?left_id={entity_id}&right_id={entity_id}&language=ko|en|ja`

The endpoint makes two upstream overview requests using the existing server-side GenRank proxy/cache. It intersects question slugs and model IDs, then reports both proportions and sample counts.

## Important limitations
- This is a measured comparison, not proof that one brand is better.
- Different question sets, model sets, language indexes, weeks, or methodology versions must not be treated as directly comparable.
- The existing user-provided ChatGPT-hosted domain is not automatically connected to this repository. Deploy this branch to an ASGI host or explicitly connect the domain to that backend.
- A public API key is never embedded in the browser.
