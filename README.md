# KhetMitra 🌱

### The right farming knowledge, in your language.

KhetMitra is a multilingual agricultural knowledge discovery platform designed to help Indian farmers find relevant agricultural advisories in their preferred language.

Powered exclusively by **BharatGen Param 2 Embedding**, KhetMitra enables semantic search across languages, helping farmers discover relevant existing agricultural knowledge even when the original advisory is written in another language.

## Problem

Agricultural information in India is distributed across different languages, institutions and documents. Farmers often struggle to find relevant information when their questions are expressed differently from the original published material.

## Solution

KhetMitra uses multilingual semantic embeddings to retrieve relevant agricultural advisories based on meaning rather than exact keyword matching.

## Key Features

- Multilingual agricultural semantic search.
- Cross-language advisory retrieval.
- Similar farmer question discovery.
- Crop and topic-based filtering.
- Source-attributed agricultural information.
- Expert escalation for unanswered questions.

## Technology Stack

**AI Model**
- BharatGen Param 2 Embedding

**Backend**
- Python
- FastAPI
- FAISS
- SQLite / PostgreSQL (as implemented)

**Frontend**
- React
- TypeScript
- Vite
- Tailwind CSS

## Architecture

Farmer Query → React Frontend → FastAPI Backend → Param 2 Embedding → FAISS Similarity Search → Agricultural Knowledge Base → Retrieved Results.

## Setup

### Backend

```bash
cd Backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Configure the required environment variables in `.env`.

Start the backend using the actual application entry point.

### Frontend

```bash
cd Frontend
npm install
npm run dev
```

Configure the frontend API URL in its environment file.

## AI Model Usage

KhetMitra uses BharatGen Param 2 Embedding as its only AI model for semantic embedding and multilingual retrieval.

No generative LLM or alternative embedding model is intended to run inside the product.

See `docs/EMBEDDATHON_COMPLIANCE.md` for the complete model-call documentation.

## Evaluation

Evaluation results, test queries, retrieval metrics and known limitations are documented in the evaluation section. Only measured results are reported.

## Future Scope

- Expand retrieval across all 22 supported Indian languages.
- Grow the verified agricultural knowledge base.
- Improve multilingual retrieval accuracy.
- Expand farmer and agricultural expert connectivity.

## Acknowledgements

Built for BharatGen Embeddathon 2026 at Techfest, IIT Bombay.

## License

Add the applicable project license here.
