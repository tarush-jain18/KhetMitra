"""Read and curate source-attributed knowledge-base records."""
from typing import Any
from fastapi import APIRouter, Header, HTTPException
from pydantic import BaseModel, Field, HttpUrl

from app.services.knowledge_store import add_advisory, records
from app.services.advisory_index import rebuild_index
from app.services.param2_service import Param2Error, Param2NotConfigured, param2_service

router = APIRouter(prefix="/api/advisories", tags=["Advisories"])


class AdvisoryInput(BaseModel):
    id: str | None = None
    crop: str = Field(min_length=1, max_length=100)
    topic: str = Field(min_length=1, max_length=120)
    language: str = Field(min_length=2, max_length=16)
    content: str = Field(min_length=10, max_length=12000)
    source_name: str = Field(min_length=2, max_length=200)
    source_url: HttpUrl
    source_license: str = Field(default="unknown", min_length=2, max_length=200)
    category: str = Field(min_length=2, max_length=100)
    metadata: dict[str, Any] = {}


@router.get("")
def list_advisories():
    items = records("advisories")
    for item in items:
        item.pop("embedding", None)
    return {"items": items, "count": len(items)}


@router.post("", status_code=201)
async def create_advisory(body: AdvisoryInput, x_admin_token: str | None = Header(default=None)):
    from app.core.config import ADMIN_TOKEN
    if not ADMIN_TOKEN or x_admin_token != ADMIN_TOKEN:
        raise HTTPException(status_code=403, detail="Knowledge-base admin token is missing or invalid.")
    text = f"Crop: {body.crop}\nTopic: {body.topic}\n{body.content}"
    try:
        embedding = await param2_service.embed_document(text)
    except Param2NotConfigured as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except Param2Error as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    item = body.model_dump(mode="json")
    item["source_url"] = str(body.source_url)
    saved = add_advisory(item, embedding, verification_status="unverified")
    rebuild_index()
    return saved
