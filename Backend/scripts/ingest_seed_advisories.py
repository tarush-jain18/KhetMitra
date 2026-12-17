"""Ingest a small, source-checked ICAR-IIWBR wheat advisory set with live Param 2."""
import asyncio
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from app.services.advisory_index import rebuild_index
from app.services.knowledge_store import add_advisory, initialize, records
from app.services.param2_service import Param2Service

CHECKED_ON = "2026-12-17"
EN_URL = "https://iiwbr.org.in/wp-content/uploads/2025/11/Crop-advisoryEnglish-dec-1_152025.pdf"
HI_URL = "https://iiwbr.org.in/wp-content/uploads/2025/11/Crop-advisoryHindi-dec-1_152025.pdf"
SOURCE_NAME = "ICAR-Indian Institute of Wheat and Barley Research, Karnal"
LICENSE_NOTE = "Official public advisory; reuse/licensing terms not stated"

# Concise paraphrases of source passages, kept in the source document's language.
# The source text and language were checked against the linked official PDFs.
ADVISORIES = [
    {
        "id": "iiwbr-2025-12-en-first-irrigation",
        "crop": "wheat", "topic": "first irrigation", "language": "en",
        "category": "irrigation",
        "content": "For wheat sown in the first week of November, plan the first irrigation 20–25 days after sowing to support uniform crop establishment.",
        "source_name": SOURCE_NAME, "source_url": EN_URL, "source_license": LICENSE_NOTE,
        "metadata": {"publication_period": "2025-12-01 to 2025-12-15",
                      "provenance_checked_on": CHECKED_ON,
                      "verification_basis": "Paraphrase checked against the official English advisory PDF.",
                      "freshness_note": "Dated 2025; confirm recommendations against current local advice."},
    },
    {
        "id": "iiwbr-2025-12-hi-first-irrigation",
        "crop": "wheat", "topic": "पहली सिंचाई", "language": "hi",
        "category": "irrigation",
        "content": "5 नवंबर के बाद बोई गई गेहूँ की फसल में पहली सिंचाई 21–25 दिन बाद करें और पानी उचित मात्रा में दें।",
        "source_name": SOURCE_NAME, "source_url": HI_URL, "source_license": LICENSE_NOTE,
        "metadata": {"publication_period": "2025-12-01 to 2025-12-15",
                      "provenance_checked_on": CHECKED_ON,
                      "verification_basis": "परामर्श आधिकारिक हिंदी PDF से मिलाया गया है।",
                      "freshness_note": "2025 का परामर्श; वर्तमान स्थानीय सलाह की पुष्टि करें।"},
    },
    {
        "id": "iiwbr-2025-12-en-yellowing-nitrogen",
        "crop": "wheat", "topic": "yellowing and nitrogen", "language": "en",
        "category": "nutrient-management",
        "content": "If wheat shows yellowing, do not apply extra urea. Avoid nitrogen application during fog or persistently cloudy conditions.",
        "source_name": SOURCE_NAME, "source_url": EN_URL, "source_license": LICENSE_NOTE,
        "metadata": {"publication_period": "2025-12-01 to 2025-12-15",
                      "provenance_checked_on": CHECKED_ON,
                      "verification_basis": "Paraphrase checked against the official English advisory PDF.",
                      "freshness_note": "Dated 2025; confirm recommendations against current local advice."},
    },
    {
        "id": "iiwbr-2025-12-hi-yellowing-nitrogen",
        "crop": "wheat", "topic": "फसल का पीलापन और नाइट्रोजन", "language": "hi",
        "category": "nutrient-management",
        "content": "गेहूँ की फसल में पीलापन दिखे तो अतिरिक्त यूरिया न डालें। कोहरे या लगातार बादल वाली स्थिति में नाइट्रोजन का प्रयोग टालें।",
        "source_name": SOURCE_NAME, "source_url": HI_URL, "source_license": LICENSE_NOTE,
        "metadata": {"publication_period": "2025-12-01 to 2025-12-15",
                      "provenance_checked_on": CHECKED_ON,
                      "verification_basis": "परामर्श आधिकारिक हिंदी PDF से मिलाया गया है।",
                      "freshness_note": "2025 का परामर्श; वर्तमान स्थानीय सलाह की पुष्टि करें।"},
    },
]


async def main():
    initialize()
    existing = {row["id"] for row in records("advisories")}
    service = Param2Service()
    for item in ADVISORIES:
        if item["id"] in existing:
            continue
        text = f"Crop: {item['crop']}\nTopic: {item['topic']}\n{item['content']}"
        vector = await service.embed_document(text)
        if service.last_http_status != 200 or len(vector) != 2048:
            raise RuntimeError("Param 2 did not return a valid 2,048-dimensional embedding.")
        add_advisory(item, vector, verification_status="source_verified",
                     embedding_model="param2-embedding")
        print(f"Ingested {item['id']}: HTTP {service.last_http_status}, dimensions={len(vector)}")
    count = rebuild_index()
    print(f"Persisted FAISS index: {count} vectors at {Path('data/advisories.faiss')}")
    print(f"Advisories in seed manifest: {len(ADVISORIES)}")


if __name__ == "__main__":
    asyncio.run(main())
