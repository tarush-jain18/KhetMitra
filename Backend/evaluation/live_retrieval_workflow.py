"""Exercise the real Param 2 + persisted FAISS API workflow (no mocked vectors)."""
import asyncio
import sys
from pathlib import Path

import httpx

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.main import app
from app.services.advisory_index import rebuild_index
from app.services.knowledge_store import initialize
from app.services.param2_service import param2_service

HINDI_YELLOW_QUERY = "मेरी गेहूँ की फसल पीली पड़ रही है, क्या यूरिया डालना चाहिए?"
CASES = [
    {
        "name": "Hindi query to English advisory",
        "query": HINDI_YELLOW_QUERY,
        "language": "hi", "category": "nutrient-management", "advisory_language": "en",
        "expected": "iiwbr-2025-12-en-yellowing-nitrogen",
    },
    {
        "name": "English query to Hindi advisory",
        "query": "My wheat is yellowing. Should I apply extra urea during foggy weather?",
        "language": "en", "category": "nutrient-management", "advisory_language": "hi",
        "expected": "iiwbr-2025-12-hi-yellowing-nitrogen",
        "similar_to": HINDI_YELLOW_QUERY,
    },
    {
        "name": "Hindi paraphrase to English advisory",
        "query": "गेहूं बोने के बाद पहली बार सिंचाई कितने दिन में करनी चाहिए?",
        "language": "hi", "category": "irrigation", "advisory_language": "en",
        "expected": "iiwbr-2025-12-en-first-irrigation",
    },
    {
        "name": "English paraphrase to Hindi advisory",
        "query": "How long after sowing should I water wheat for the first time?",
        "language": "en", "category": "irrigation", "advisory_language": "hi",
        "expected": "iiwbr-2025-12-hi-first-irrigation",
    },
    {
        "name": "Irrelevant query",
        "query": "Who won the latest cricket match and what was the score?",
        "language": "en", "expected": None,
    },
]


async def main():
    initialize()
    rebuild_index()
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as client:
        results = []
        for case in CASES:
            payload = {key: case[key] for key in
                       ("query", "language", "category", "advisory_language") if key in case}
            response = await client.post("/api/search", json=payload)
            if response.status_code != 200:
                raise RuntimeError(f"{case['name']} endpoint HTTP {response.status_code}: {response.text}")
            data = response.json()
            hits = data["results"]
            first_id = hits[0]["id"] if hits else None
            api_status = param2_service.last_http_status
            print(f"{case['name']}: API HTTP {api_status}; endpoint HTTP {response.status_code}; "
                  f"top={first_id}; score={hits[0]['relevance'] if hits else None}; hits={len(hits)}")
            if api_status != 200:
                raise RuntimeError(f"{case['name']} did not use a successful live Param 2 request.")
            if case["expected"] and first_id != case["expected"]:
                raise RuntimeError(f"{case['name']} expected {case['expected']} but got {first_id}.")
            if not case["expected"] and hits:
                raise RuntimeError(f"Irrelevant query unexpectedly returned an advisory: {first_id}.")
            if case.get("similar_to") and not any(item["question"] == case["similar_to"]
                                                   for item in data["similar_questions"]):
                raise RuntimeError("Cross-language paraphrased question was not retrieved as similar.")
            results.append(data)
        print("Cross-language, paraphrase, category/language filter, and irrelevant-query checks: PASS")


if __name__ == "__main__":
    asyncio.run(main())
