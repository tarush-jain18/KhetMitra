# Krishi Kalyan 2.0

**Ask in Your Language. Find Knowledge Across India.**

Krishi Kalyan 2.0 is a multilingual agricultural knowledge retrieval application. It embeds the farmer's question and source-attributed advisories with BharatGen Param 2 Embedding, ranks them by vector dot product, and displays original advisory text with its source. It does not generate or translate answers.

## Current state

- The app shell and API implement the retrieval flow, source attribution, crop/topic/category/language filters, similar question matching, expert escalation, SQLite persistence, and admin advisory ingestion.
- The local knowledge base includes four source-checked wheat advisory paraphrases (two English, two Hindi) from official ICAR-IIWBR December 2025 PDFs. They are marked with their source URLs and date; reuse terms were not stated, and they are not current-season guidance.
- Param 2 connectivity and live retrieval are verified in the configured local backend. The secret stays in the ignored `.env`; no substitute model is used.
- No benchmark score is claimed. The evaluation file is empty because the four seed records do not yet have human-reviewed relevance labels.

## Run locally

Backend (Python 3.11+):

```sh
cd Backend
cp .env.example .env
# Set BHARATGEN_API_KEY to the raw key from the competition dashboard.
# PARAM2_API_URL defaults to the verified official endpoint; never commit .env.
python -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

The API uses SQLite at `DATABASE_PATH` (default `Backend/data/krishi_kalyan.db`). Set `ADMIN_TOKEN` to a private value before creating advisories. Health is at `/health`, API docs at `/docs`, and the list route is `GET /api/advisories`.

Frontend (Flutter):

```sh
cd Frontend
flutter pub get
flutter run --dart-define=API_BASE_URL=http://127.0.0.1:8000
```

For an Android emulator, use `http://10.0.2.2:8000`; for a phone, use the development computer's LAN address. For deployment, set `API_BASE_URL` to the HTTPS backend URL, add the deployed frontend origin to `CORS_ORIGINS`, and configure Param 2 endpoint/admin secrets in the host's secret manager. Docker builds only the web service; Param 2 remains at the registered team's endpoint.

## API overview

- `POST /api/search`: `{ "query": "...", "language": "hi", "crop": "rice", "topic": "...", "category": "...", "advisory_language": "en", "limit": 5 }`
- `GET /api/advisories`: list active records.
- `POST /api/advisories`: add a source-attributed record; requires `X-Admin-Token`. Content is embedded using Param 2 before saving.
- `POST /api/expert/requests`: persist a no-hit question for human follow-up.
- `GET /api/expert/requests`: admin-only review inbox (`X-Admin-Token`).
- `POST /api/expert/requests/{id}/reply`: admin-only reviewed response storage.
- `GET /health`: service status and whether the Param 2 endpoint is configured.

`PARAM2_MIN_RELEVANCE` defaults to a provisional 0.50 dot-product cutoff so weak matches can produce a no-result state. Tune it with human-reviewed evaluation cases before deployment; this starter value is not a validated production threshold.

An advisory must have crop, topic, language, original content, source name, original source URL, source licence/status and category. Only ingest records after checking attribution and permission/licence. Do not add generated translations.

## Evaluation

Evaluation input format and command are in [`evaluation/README.md`](evaluation/README.md). The cases file has no human-reviewed relevance labels, so this project reports no Recall@1, Recall@5, Precision@5, MRR or benchmark quality score. The live retrieval smoke script does verify individual workflow outcomes without presenting them as a model benchmark.

Backend contract tests: `python -m unittest discover -s tests`.

Live Param 2 plus FAISS smoke test (requires the raw API key in `.env` and network access): `python evaluation/live_faiss_smoke.py`.

Live API workflow checks for cross-language retrieval, paraphrases, filters and irrelevant-query rejection: `python evaluation/live_retrieval_workflow.py`.

## Constraints and limitations

- Query embedding uses the registered team's Param 2 API endpoint. The service sends `Authorization: Bearer {raw key}` and the documented `param2-embedding` model with a string `input`; the API key stays in the backend `.env` and must never be committed.
- Search uses a persisted FAISS inner-product index over normalized 2,048-dimensional Param 2 vectors. Advisory search filters to source-verified records and applies category, crop, topic and advisory-language filters; similar farmer questions remain in SQLite.
- Search input should stay within Param 2's 2,048-token limit. The app currently bounds text length in characters but does not tokenize client-side.
- Relevance thresholds need to be selected using the human-labeled evaluation set; until then, users can inspect the displayed relevance score and source.
- Content remains in its original language. The client currently exposes Hindi, English and a subset of additional query languages; the API accepts language codes for Param 2's supported set.
- Expert requests are stored for review; no expert staffing/notification channel is configured.
