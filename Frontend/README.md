# KhetMitra React frontend

KhetMitra is a responsive React 19 + Vite + TypeScript interface for the existing Krishi Kalyan FastAPI service. It is built around source-attributed agricultural search, cross-language similar questions, expert escalation, advisory curation, and the protected expert inbox.

## Run locally

Requirements: Node.js 20.19+ (or 22.12+) and npm.

```sh
cd FrontendReact
cp .env.example .env.local
npm install
npm run dev
```

Run the FastAPI backend separately from `Backend/`:

```sh
cd Backend
uvicorn app.main:app --reload --port 8000
```

Vite runs at `http://127.0.0.1:5173`. The backend's current CORS configuration allows localhost and loopback origins for development. Set `VITE_API_BASE_URL` in `.env.local` if the backend is at another address.

## Backend integration

`src/services/knowledgeApi.ts` centralizes requests through the Axios client in `src/services/apiClient.ts`. It uses only routes mounted by the current FastAPI application:

| UI flow | Request | Request/response contract |
|---|---|---|
| Agricultural search | `POST /api/search` | Sends `query`, `language`, and optional `crop`, `topic`, `category`, `advisory_language`; reads `results`, `similar_questions`, `latency_ms`, `message`. |
| Farmer expert escalation | `POST /api/expert/requests` | Sends `question`, `language`, optional `contact`; reads request `id`, `status`, and `message`. |
| List advisories | `GET /api/advisories` | Reads `{ items, count }`. |
| Add advisory | `POST /api/advisories` | Sends crop, topic, language, original content, source name/URL, source-license status, category and metadata with `X-Admin-Token`. New submissions are marked unverified by the backend. |
| Expert inbox | `GET /api/expert/requests` | Requires `X-Admin-Token`; reads `{ items }`. |
| Expert reply | `POST /api/expert/requests/{id}/reply` | Requires `X-Admin-Token`; sends `{ reply }`. |

The admin token is entered by the operator and kept only in the current browser tab's `sessionStorage`. The React bundle contains no BharatGen API key or admin credential. React calls FastAPI only; the backend continues to own Param 2 embedding and FAISS retrieval.

## Project checks

```sh
npm run typecheck
npm run build
```

## Scope

The current Flutter `lib/main.dart` launches the Param 2 knowledge search screen. This React app carries that active experience over, including similar-question search, plus the currently mounted advisory and expert admin routes. Older Flutter login, dashboard, weather, crop, profile and reporting screens remain in `../Frontend/` as a backup; they are not current routes in the active React or mounted FastAPI application and have not been replaced with invented APIs. The Flutter project is not deleted or modified by this migration.
