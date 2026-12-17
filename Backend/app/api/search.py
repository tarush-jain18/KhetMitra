"""Semantic advisory and similar-question retrieval endpoints."""
import json
import time
from typing import Optional

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field, field_validator

from app.services.knowledge_store import records, save_question
from app.services.advisory_index import search_vectors
from app.core.config import PARAM2_MIN_RELEVANCE
from app.services.param2_service import (
    EXPECTED_DIMENSIONS, Param2Error, Param2NotConfigured, param2_service,
)

router = APIRouter(prefix="/api", tags=["Param 2 Search"])


class SearchRequest(BaseModel):
    query: str = Field(min_length=2, max_length=2000)
    language: str = Field(default="auto", max_length=16)
    crop: Optional[str] = None
    topic: Optional[str] = None
    category: Optional[str] = None
    advisory_language: Optional[str] = None
    user_id: Optional[str] = None
    limit: int = Field(default=5, ge=1, le=20)

    @field_validator("query")
    @classmethod
    def query_must_contain_text(cls, value: str) -> str:
        value = value.strip()
        if len(value) < 2:
            raise ValueError("Enter at least two non-space characters.")
        return value


def similarity(left: list[float], right: list[float]) -> float:
    if len(left) != EXPECTED_DIMENSIONS or len(right) != EXPECTED_DIMENSIONS:
        return 0.0
    return sum(a * b for a, b in zip(left, right))


@router.post("/search")
async def search(body: SearchRequest):
    started = time.perf_counter()
    try:
        query_embedding = await param2_service.embed_query(body.query.strip())
    except Param2NotConfigured as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except Param2Error as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    save_question(body.query.strip(), body.language, body.user_id, query_embedding)
    hits = []
    rows_by_id = {row["id"]: row for row in records("advisories")}
    for advisory_id, score in search_vectors(query_embedding):
        row = rows_by_id.get(advisory_id)
        if row is None or row.get("verification_status") != "source_verified":
            continue
        if body.crop and body.crop.casefold() not in row["crop"].casefold():
            continue
        if body.topic and body.topic.casefold() not in row["topic"].casefold():
            continue
        if body.category and body.category.casefold() != row["category"].casefold():
            continue
        if body.advisory_language and body.advisory_language.casefold() != row["language"].casefold():
            continue
        item = dict(row)
        item.pop("embedding", None)
        item["metadata"] = json.loads(item["metadata"])
        item["relevance"] = round(score, 4)
        if score >= PARAM2_MIN_RELEVANCE:
            hits.append(item)
    hits.sort(key=lambda item: item["relevance"], reverse=True)
    # Similar questions are retrieved by the same Param 2 vector space.
    similar_by_question = {}
    for row in records("farmer_questions"):
        if row["question"] == body.query.strip():
            continue
        score = similarity(query_embedding, json.loads(row["embedding"]))
        if score >= PARAM2_MIN_RELEVANCE:
            key = (" ".join(row["question"].split()).casefold(), row["language"].casefold())
            candidate = {"id": row["id"], "question": row["question"],
                         "language": row["language"], "relevance": round(score, 4)}
            if key not in similar_by_question or candidate["relevance"] > similar_by_question[key]["relevance"]:
                similar_by_question[key] = candidate
    similar = sorted(similar_by_question.values(), key=lambda item: item["relevance"], reverse=True)
    return {"query": body.query, "results": hits[:body.limit],
            "similar_questions": similar[:5],
            "latency_ms": round((time.perf_counter() - started) * 1000, 1),
            "message": "No matching source-verified advisory is available yet." if not hits else None}
