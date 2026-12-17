"""SQLite persistence for source-attributed advisories and farmer questions."""
import json
import os
import sqlite3
import uuid
from contextlib import contextmanager

from app.core.config import DATABASE_PATH


@contextmanager
def connection():
    os.makedirs(os.path.dirname(os.path.abspath(DATABASE_PATH)), exist_ok=True)
    db = sqlite3.connect(DATABASE_PATH)
    db.row_factory = sqlite3.Row
    try:
        yield db
        db.commit()
    finally:
        db.close()


def initialize():
    with connection() as db:
        db.executescript("""
        CREATE TABLE IF NOT EXISTS advisories (
          id TEXT PRIMARY KEY, crop TEXT NOT NULL, topic TEXT NOT NULL,
          language TEXT NOT NULL, content TEXT NOT NULL, source_name TEXT NOT NULL,
          source_url TEXT NOT NULL, source_license TEXT NOT NULL DEFAULT 'unknown',
          category TEXT NOT NULL, metadata TEXT NOT NULL,
          embedding TEXT NOT NULL, embedding_model TEXT NOT NULL DEFAULT '',
          verification_status TEXT NOT NULL DEFAULT 'unverified',
          created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS farmer_questions (
          id TEXT PRIMARY KEY, question TEXT NOT NULL, language TEXT NOT NULL,
          user_id TEXT, embedding TEXT NOT NULL DEFAULT '[]', created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS expert_requests (
          id TEXT PRIMARY KEY, question TEXT NOT NULL, language TEXT NOT NULL,
          contact TEXT, status TEXT DEFAULT 'pending', reply TEXT,
          created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );
        CREATE INDEX IF NOT EXISTS idx_advisories_crop ON advisories(crop);
        CREATE INDEX IF NOT EXISTS idx_advisories_language ON advisories(language);
        """)
        columns = {row[1] for row in db.execute("PRAGMA table_info(advisories)")}
        if "source_license" not in columns:
            db.execute("ALTER TABLE advisories ADD COLUMN source_license TEXT NOT NULL DEFAULT 'unknown'")
        if "embedding_model" not in columns:
            db.execute("ALTER TABLE advisories ADD COLUMN embedding_model TEXT NOT NULL DEFAULT ''")
        if "verification_status" not in columns:
            db.execute("ALTER TABLE advisories ADD COLUMN verification_status TEXT NOT NULL DEFAULT 'unverified'")
        question_columns = {row[1] for row in db.execute("PRAGMA table_info(farmer_questions)")}
        if "embedding" not in question_columns:
            db.execute("ALTER TABLE farmer_questions ADD COLUMN embedding TEXT NOT NULL DEFAULT '[]'")
        expert_columns = {row[1] for row in db.execute("PRAGMA table_info(expert_requests)")}
        if "reply" not in expert_columns:
            db.execute("ALTER TABLE expert_requests ADD COLUMN reply TEXT")


def records(table: str):
    if table not in {"advisories", "farmer_questions", "expert_requests"}:
        raise ValueError("Unsupported table")
    with connection() as db:
        return [dict(row) for row in db.execute(f"SELECT * FROM {table}").fetchall()]


def add_advisory(item: dict, embedding: list[float], verification_status: str = "unverified",
                 embedding_model: str = "param2-embedding") -> dict:
    advisory_id = item.get("id") or str(uuid.uuid4())
    with connection() as db:
        db.execute("""INSERT INTO advisories
          (id,crop,topic,language,content,source_name,source_url,source_license,category,metadata,embedding,
           embedding_model,verification_status)
          VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)""",
          (advisory_id,item["crop"],item["topic"],item["language"],item["content"],
           item["source_name"],item["source_url"],item.get("source_license", "unknown"),item["category"],
           json.dumps(item.get("metadata", {}), ensure_ascii=False), json.dumps(embedding),
           embedding_model, verification_status))
    return {**item, "id": advisory_id, "verification_status": verification_status,
            "embedding_model": embedding_model}


def save_question(question: str, language: str, user_id: str | None, embedding: list[float]):
    question_id = str(uuid.uuid4())
    with connection() as db:
        db.execute("INSERT INTO farmer_questions(id,question,language,user_id,embedding) VALUES(?,?,?,?,?)",
                   (question_id, question, language, user_id, json.dumps(embedding)))
    return question_id


def add_expert_request(question: str, language: str, contact: str | None):
    request_id = str(uuid.uuid4())
    with connection() as db:
        db.execute("INSERT INTO expert_requests(id,question,language,contact) VALUES(?,?,?,?)",
                   (request_id, question, language, contact))
    return request_id


def update_expert_request(request_id: str, reply: str):
    with connection() as db:
        cursor = db.execute(
            "UPDATE expert_requests SET reply=?,status='reviewed' WHERE id=?",
            (reply, request_id),
        )
        return cursor.rowcount > 0
