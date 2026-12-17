"""Runtime configuration for the Param 2 retrieval application."""

import os
from dotenv import load_dotenv

load_dotenv()


PARAM2_API_URL = os.getenv(
    "PARAM2_API_URL",
    "https://api-3cf4b59f.bharatgen.com/v1/embeddings",
).strip()
BHARATGEN_API_KEY = os.getenv("BHARATGEN_API_KEY", "").strip()
DATABASE_PATH = os.getenv("DATABASE_PATH", "./data/krishi_kalyan.db")
PARAM2_TIMEOUT_SECONDS = float(os.getenv("PARAM2_TIMEOUT_SECONDS", "30"))
PARAM2_MIN_RELEVANCE = float(os.getenv("PARAM2_MIN_RELEVANCE", "0.50"))
ADMIN_TOKEN = os.getenv("ADMIN_TOKEN", "").strip()
CORS_ORIGINS = [origin.strip() for origin in os.getenv("CORS_ORIGINS", "").split(",") if origin.strip()]
