"""V4 comparison engine: evidence-led, same-language brand comparison."""
import asyncio
from fastapi import APIRouter, HTTPException, Query
from app import check_language, genrank, safe_segment

router = APIRouter()

def _question_map(payload):
    result = {}
    for question in payload.get("questions", []) or []:
        slug = question.get("slug")
        if not slug:
            continue
        per_model = {}
        for model in question.get("models", []) or []:
            trials = int(model.get("trials") or 0)
            mentions = int(model.get("mentions") or 0)
            if trials > 0:
                per_model[model.get("model_id", "unknown")] = {
                    "trials": trials, "mentions": mentions,
                    "rate": mentions / trials
                }
        result[slug] = {
            "text": question.get("text") or slug,
            "models": per_model,
            "status": question.get("status"),
            "week": question.get("to_week") or question.get("week_start") or ""
        }
    return result

def _major_version(payload):
    version = (payload.get("meta") or {}).get("methodology_version") or ""
    return version.split(".", 1)[0] if version else None

def build_comparison(left, right):
    left_questions = _question_map(left)
    right_questions = _question_map(right)
    left_major, right_major = _major_version(left), _major_version(right)
    methodology_compatible = not (left_major and right_major and left_major != right_major)
    rows = []
    if methodology_compatible:
        for slug in sorted(set(left_questions) & set(right_questions)):
            lq, rq = left_questions[slug], right_questions[slug]
            # Different editions are not directly comparable. Unknown weeks
            # are excluded rather than silently treated as the same edition.
            if not lq["week"] or lq["week"] != rq["week"]:
                continue
            models = []
            for model_id in sorted(set(lq["models"]) & set(rq["models"])):
                a, b = lq["models"][model_id], rq["models"][model_id]
                models.append({
                    "model_id": model_id,
                    "left": a, "right": b,
                    "gap": a["rate"] - b["rate"]
                })
            if models:
                rows.append({
                    "slug": slug,
                    "question": lq["text"],
                    "week": lq["week"],
                    "models": models,
                    "max_abs_gap": max(abs(x["gap"]) for x in models)
                })
    rows.sort(key=lambda x: x["max_abs_gap"], reverse=True)
    return {
        "matched_questions": len(rows),
        "methodology_compatible": methodology_compatible,
        "questions": rows,
        "method": "동일 측정 주차·동일 질문·동일 AI 표면의 mentions/trials 비율 비교",
        "caveat": "관찰된 언급률 차이이며 추천 품질, 원인 또는 인과관계를 뜻하지 않습니다."
    }

@router.get("/api/compare")
async def compare_brands(
    left_id: str = Query(min_length=1, max_length=180),
    right_id: str = Query(min_length=1, max_length=180),
    language: str = "ko"
):
    check_language(language)
    safe_segment(left_id, "첫 번째 브랜드 ID")
    safe_segment(right_id, "두 번째 브랜드 ID")
    if left_id == right_id:
        raise HTTPException(400, detail={"code":"SAME_ENTITY","message":"서로 다른 브랜드 두 개를 선택하세요."})
    left, right = await asyncio.gather(
        genrank(f"/entities/{left_id}/overview", {"language": language}),
        genrank(f"/entities/{right_id}/overview", {"language": language})
    )
    comparison = build_comparison(left, right)
    return {
        "source": "GenRank.com",
        "language": language,
        "left_entity": left.get("entity", {}),
        "right_entity": right.get("entity", {}),
        "left_week": max([q.get("to_week", "") for q in left.get("questions", [])] or [""]),
        "right_week": max([q.get("to_week", "") for q in right.get("questions", [])] or [""]),
        "left_methodology": _major_version(left),
        "right_methodology": _major_version(right),
        **comparison
    }
