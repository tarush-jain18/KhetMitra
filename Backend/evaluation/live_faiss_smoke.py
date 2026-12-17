"""Live Param 2 + FAISS cross-language smoke test using a public ICAR advisory."""
import asyncio
import sys
from pathlib import Path

import faiss
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app.services.param2_service import Param2Service

SOURCE_URL = "https://iiwbr.org.in/wp-content/uploads/2025/02/Major-Advisory-1-15-March-2025.pdf"
ADVISORIES = [
    (
        "wheat-yellowing",
        "If there is yellowing in the wheat crop, do not use excessive nitrogen (urea). Avoid nitrogen in fog or cloudy conditions.",
    ),
    ("irrigation", "Timely and judiciously irrigate fields to save water and cut costs."),
    ("weed-management", "Proper weed management needs to be followed at this stage."),
]


async def main():
    service = Param2Service()
    english = await service.embed_query("What should I do if my wheat crop is yellowing?")
    print(f"English query: HTTP {service.last_http_status}; dimensions={len(english)}; dtype=float")
    hindi = await service.embed_query("मेरी गेहूं की फसल पीली हो रही है, क्या यूरिया डालूं?")
    print(f"Hindi query: HTTP {service.last_http_status}; dimensions={len(hindi)}; dtype=float")
    documents = await service.embed_documents([text for _, text in ADVISORIES])
    print(f"Source documents: HTTP {service.last_http_status}; count={len(documents)}; dimensions={len(documents[0])}")

    matrix = np.asarray(documents, dtype=np.float32)
    index = faiss.IndexFlatIP(matrix.shape[1])
    index.add(matrix)
    scores, positions = index.search(np.asarray([hindi], dtype=np.float32), k=len(ADVISORIES))
    ranking = [(ADVISORIES[int(position)][0], round(float(score), 4))
               for score, position in zip(scores[0], positions[0])]
    print("Hindi query → English advisory FAISS ranking:", ranking)
    print("Source:", SOURCE_URL)
    if ranking[0][0] != "wheat-yellowing":
        raise SystemExit("Cross-language retrieval smoke test failed: expected wheat-yellowing as the top match.")
    print("Cross-language retrieval smoke test: PASS")


if __name__ == "__main__":
    asyncio.run(main())
