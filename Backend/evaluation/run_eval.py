"""Run the labeled retrieval evaluation against the configured live API."""
import asyncio
import json
import statistics
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.api.search import SearchRequest, search
from app.services.knowledge_store import initialize


async def main():
    initialize()
    cases = [json.loads(line) for line in Path(__file__).with_name("cases.jsonl").read_text().splitlines() if line.strip()]
    if not cases:
        print("No human-verified evaluation cases. No scores computed.")
        return
    recall1 = recall5 = precision5 = mrr = cross = no_hit = 0.0
    latencies = []
    for case in cases:
        start = time.perf_counter()
        result = await search(SearchRequest(query=case["query"], language=case["query_language"], limit=5))
        latencies.append((time.perf_counter() - start) * 1000)
        expected = set(case["relevant_advisory_ids"])
        ids = [hit["id"] for hit in result["results"]]
        hits = [index + 1 for index, item in enumerate(ids) if item in expected]
        recall1 += float(bool(hits and hits[0] == 1))
        recall5 += float(bool(hits))
        precision5 += len(set(ids[:5]) & expected) / 5
        mrr += 1 / min(hits) if hits else 0
        no_hit += float(not ids)
        cross += float(bool(hits and any(
            hit.get("language", "").casefold() != case["query_language"].casefold()
            for hit in result["results"] if hit["id"] in expected
        )))
    n = len(cases)
    print(json.dumps({
        "cases": n, "Recall@1": recall1 / n, "Recall@5": recall5 / n,
        "Precision@5": precision5 / n, "MRR": mrr / n,
        "cross_language_hit_rate": cross / n,
        "mean_latency_ms": statistics.mean(latencies),
        "irrelevant_or_no_hit_rate": no_hit / n,
    }, indent=2))


if __name__ == "__main__":
    asyncio.run(main())
