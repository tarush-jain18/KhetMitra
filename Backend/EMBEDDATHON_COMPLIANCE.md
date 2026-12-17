# BharatGen Embeddathon 2026 Compliance

## Product and model use

The active product is Krishi Kalyan 2.0, a retrieval application. The only AI model used by the active application is **BharatGen Param 2 Embedding 1.4B** (`bharatgenai/Param2-Embedding-1.4B`). The model creates embeddings only. It does not generate farmer-facing answers, translate content, diagnose images, or rerank results.

The model weights and usage are described by [BharatGen's model announcement](https://bharatgen.com/blogs/introducing-param-2-embedding-model/) and the [official model card](https://huggingface.co/bharatgenai/Param2-Embedding-1.4B). The hosted competition API uses the request contract provided for that endpoint: model `param2-embedding` and a single string in `input`. Successful live requests returned 2,048-element float embeddings. The model weights are Apache 2.0. This app calls only `/v1/embeddings`; it does not call `/v1/rerank` or `/v1/score`.

## Param 2 calls

| Call | Purpose | Input |
|---|---|---|
| Query embedding | `/api/search` embeds the farmer's query for semantic retrieval and similar-question matching | `model: "param2-embedding"` and string `input` |
| Document embedding | `POST /api/advisories` embeds an admin-submitted source advisory before persistence | `model: "param2-embedding"` and string `input` |

The hosted endpoint uses `Authorization: Bearer {BHARATGEN_API_KEY}`. The key is loaded as a raw secret and the client adds exactly one `Bearer ` prefix. Requests use a configurable timeout and retry transient failures up to two times. Vector dimensions and finite values are validated, then L2-normalized before storage/search. Query results are ranked with dot product.

## Other models and external services

No other AI model endpoint is called by the active FastAPI application or the new retrieval screen. Legacy Gemini, Whisper, local predictor modules, their model download script, and their associated runtime routes were removed from the backend. Backend dependencies include FastAPI, HTTPX, Pydantic, Uvicorn, NumPy, and FAISS CPU for vector retrieval checks. SQLite, JSON serialization, Flutter, and Firebase client initialization elsewhere in the inherited app are not AI models. The old model-specific screens beyond the knowledge search are not part of the new API contract and should not be used as the competition demo flow.

No conventional weather service is currently called by the active backend. No answer-generation or translation service is called.

## Data sources, attribution, and licensing

The local seed corpus contains four concise paraphrases from the paired official ICAR-IIWBR English and Hindi wheat advisories for 1–15 December 2025. Each row stores the original PDF URL, language, crop, topic, Param 2 model name, and `source_verified` provenance status. The source text and provenance were checked against the institute's PDFs; this does not claim agronomic review beyond the institute's own advisory or permission to redistribute. Their publication period is retained in metadata. Do not add generated translations.

## Search and evaluation

The app stores Param 2 vectors and advisory/question metadata in SQLite and persists a FAISS inner-product index at `data/advisories.faiss`, with advisory IDs in a sidecar JSON file. Only `source_verified` rows with the expected model and 2,048 finite dimensions enter the index. Search also applies crop, topic, category, advisory-language, and relevance filters. Evaluation code and the empty labeled case file are in `evaluation/`; smoke checks verify workflow behavior, not a statistically meaningful quality benchmark.

## Known limitations

- Cross-lingual search has been exercised live against the configured endpoint and four source-checked records. The seed content is from a 2025 advisory and does not replace current local agronomic guidance.
- The registered-team hosted API contract supplied for this integration is `POST https://api-3cf4b59f.bharatgen.com/v1/embeddings`, `Authorization: Bearer {raw key}`, `Content-Type: application/json`, with `{"model":"param2-embedding","input":"..."}`. Live API calls and Hindi-to-English FAISS retrieval have been verified against this contract.
- The configured 0.50 relevance cutoff is provisional and has only been smoke-checked against a small seed set; it is not a validated production threshold. Results include their dot-product relevance score.
- Expert escalation stores a pending record and provides an admin inbox/reply flow, but does not send external notifications to a human reviewer or deliver replies to farmers.
- No human-reviewed relevance evaluation set or source reuse licence records are included yet.
