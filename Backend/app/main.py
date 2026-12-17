"""Krishi Kalyan 2.0: Param 2-only multilingual advisory retrieval."""
import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.advisories import router as advisories_router
from app.api.questions import router as expert_router
from app.api.search import router as search_router
from app.services.knowledge_store import initialize
from app.services.advisory_index import rebuild_index
from app.core.config import CORS_ORIGINS

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(name)s | %(message)s")
app = FastAPI(
    title="Krishi Kalyan 2.0",
    version="2.0.0",
    description="Source-attributed multilingual agricultural retrieval powered exclusively by BharatGen Param 2 Embedding.",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_origin_regex=r"http://(localhost|127\.0\.0\.1):\d+",
    allow_credentials=False,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["Content-Type", "X-Admin-Token"],
)
app.include_router(search_router)
app.include_router(advisories_router)
app.include_router(expert_router)


@app.on_event("startup")
def startup():
    initialize()
    rebuild_index()


@app.get("/")
def root():
    return {"product": "Krishi Kalyan 2.0", "tagline": "Ask in Your Language. Find Knowledge Across India."}


@app.get("/health")
def health():
    from app.services.param2_service import Param2NotConfigured, Param2Service
    try:
        Param2Service._validate_config()
        return {"status": "ok", "param2_configured": True}
    except Param2NotConfigured as exc:
        return {"status": "ok", "param2_configured": False,
                "param2_configuration_error": str(exc)}
