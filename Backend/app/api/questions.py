"""Farmer expert escalation endpoint."""
from fastapi import APIRouter, Header, HTTPException
from pydantic import BaseModel, Field
from app.services.knowledge_store import add_expert_request, records, update_expert_request

router = APIRouter(prefix="/api/expert", tags=["Expert Escalation"])

class EscalationInput(BaseModel):
    question: str = Field(min_length=2, max_length=4000)
    language: str = Field(default="auto", max_length=16)
    contact: str | None = Field(default=None, max_length=200)

class ExpertReply(BaseModel):
    reply: str = Field(min_length=2, max_length=4000)

def _require_admin(token: str | None):
    from app.core.config import ADMIN_TOKEN
    if not ADMIN_TOKEN or token != ADMIN_TOKEN:
        raise HTTPException(status_code=403, detail="Knowledge-base admin token is missing or invalid.")

@router.post("/requests", status_code=201)
def create_request(body: EscalationInput):
    request_id = add_expert_request(body.question, body.language, body.contact)
    return {"id": request_id, "status": "pending", "message": "Your question has been submitted for expert review."}

@router.get("/requests")
def list_requests(x_admin_token: str | None = Header(default=None)):
    _require_admin(x_admin_token)
    return {"items": records("expert_requests")}

@router.post("/requests/{request_id}/reply")
def reply_to_request(request_id: str, body: ExpertReply, x_admin_token: str | None = Header(default=None)):
    _require_admin(x_admin_token)
    if not update_expert_request(request_id, body.reply.strip()):
        raise HTTPException(status_code=404, detail="Expert request not found.")
    return {"id": request_id, "status": "reviewed"}
