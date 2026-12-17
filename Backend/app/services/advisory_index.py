"""Persisted FAISS index for source-verified Param 2 advisory vectors."""
import json
import os
from pathlib import Path

import faiss
import numpy as np

from app.services import knowledge_store
from app.services.param2_service import EXPECTED_DIMENSIONS

MODEL_NAME = "param2-embedding"
def _paths():
    base = Path(knowledge_store.DATABASE_PATH).resolve().parent
    return base / "advisories.faiss", base / "advisories.faiss.ids.json"


def rebuild_index() -> int:
    rows = knowledge_store.records("advisories")
    eligible = [row for row in rows
                if row.get("verification_status") == "source_verified"
                and row.get("embedding_model") == MODEL_NAME]
    vectors, ids = [], []
    for row in eligible:
        try:
            vector = np.asarray(json.loads(row["embedding"]), dtype=np.float32)
        except (ValueError, TypeError):
            continue
        if vector.shape != (EXPECTED_DIMENSIONS,) or not np.isfinite(vector).all():
            continue
        vectors.append(vector)
        ids.append(row["id"])

    index = faiss.IndexFlatIP(EXPECTED_DIMENSIONS)
    if vectors:
        index.add(np.ascontiguousarray(vectors, dtype=np.float32))
    index_path, ids_path = _paths()
    index_path.parent.mkdir(parents=True, exist_ok=True)
    index_tmp = index_path.with_suffix(index_path.suffix + ".tmp")
    ids_tmp = ids_path.with_suffix(ids_path.suffix + ".tmp")
    faiss.write_index(index, str(index_tmp))
    ids_tmp.write_text(json.dumps(ids), encoding="utf-8")
    os.replace(index_tmp, index_path)
    os.replace(ids_tmp, ids_path)
    return index.ntotal


def load_or_rebuild():
    index_path, ids_path = _paths()
    try:
        index = faiss.read_index(str(index_path))
        ids = json.loads(ids_path.read_text(encoding="utf-8"))
        if index.d == EXPECTED_DIMENSIONS and index.ntotal == len(ids):
            return index, ids
    except (OSError, RuntimeError, ValueError, json.JSONDecodeError):
        pass
    rebuild_index()
    return faiss.read_index(str(index_path)), json.loads(ids_path.read_text(encoding="utf-8"))


def search_vectors(query: list[float]):
    index, ids = load_or_rebuild()
    if not ids:
        return []
    vector = np.asarray(query, dtype=np.float32)
    if vector.shape != (EXPECTED_DIMENSIONS,) or not np.isfinite(vector).all():
        return []
    scores, positions = index.search(np.ascontiguousarray([vector]), index.ntotal)
    return [(ids[int(position)], float(score))
            for score, position in zip(scores[0], positions[0]) if position >= 0]
