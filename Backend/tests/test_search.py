import os
import tempfile
import unittest
from unittest.mock import AsyncMock, patch

from fastapi.testclient import TestClient

from app.main import app
from app.api.search import similarity
from app.services import knowledge_store
from app.services.advisory_index import rebuild_index
from app.services.param2_service import Param2Error, Param2Service


class RetrievalContractTests(unittest.TestCase):
    def test_normalized_vector_dot_product(self):
        same = [0.0] * 2048
        same[0] = 1.0
        self.assertAlmostEqual(similarity(same, same), 1.0)

    def test_wrong_dimensions_are_rejected_from_scoring(self):
        self.assertEqual(similarity([1.0], [1.0]), 0.0)

    def test_health_and_unconfigured_provider_behavior(self):
        with tempfile.TemporaryDirectory() as tmp:
            with patch.object(knowledge_store, "DATABASE_PATH", os.path.join(tmp, "test.db")), \
                 patch("app.core.config.PARAM2_API_URL", ""):
                with TestClient(app) as client:
                    self.assertEqual(client.get("/health").status_code, 200)
                    response = client.post("/api/search", json={"query": "yellow leaves"})
                    self.assertEqual(response.status_code, 503)
                    self.assertIn("PARAM2_API_URL", response.json()["detail"])

    def test_expert_request_and_admin_review_flow(self):
        with tempfile.TemporaryDirectory() as tmp:
            with patch.object(knowledge_store, "DATABASE_PATH", os.path.join(tmp, "test.db")), \
                 patch("app.core.config.ADMIN_TOKEN", "test-admin-token"):
                with TestClient(app) as client:
                    created = client.post("/api/expert/requests", json={
                        "question": "मेरे गेहूँ के पत्ते पीले हो रहे हैं", "language": "hi"
                    })
                    self.assertEqual(created.status_code, 201)
                    request_id = created.json()["id"]
                    self.assertEqual(client.get("/api/expert/requests").status_code, 403)
                    headers = {"X-Admin-Token": "test-admin-token"}
                    self.assertEqual(client.get("/api/expert/requests", headers=headers).status_code, 200)
                    replied = client.post(f"/api/expert/requests/{request_id}/reply", headers=headers,
                                          json={"reply": "कृपया स्थानीय कृषि अधिकारी से सलाह लें।"})
                    self.assertEqual(replied.status_code, 200)
                    self.assertEqual(replied.json()["status"], "reviewed")

    def test_advisory_ingestion_and_retrieval_contract(self):
        vector = [0.0] * 2048
        vector[0] = 1.0
        with tempfile.TemporaryDirectory() as tmp:
            with patch.object(knowledge_store, "DATABASE_PATH", os.path.join(tmp, "test.db")), \
                 patch("app.core.config.ADMIN_TOKEN", "test-admin-token"), \
                 patch("app.api.advisories.param2_service.embed_document", new=AsyncMock(return_value=vector)), \
                 patch("app.api.search.param2_service.embed_query", new=AsyncMock(return_value=vector)):
                with TestClient(app) as client:
                    headers = {"X-Admin-Token": "test-admin-token"}
                    created = client.post("/api/advisories", headers=headers, json={
                        "crop": "wheat", "topic": "leaf yellowing", "language": "en",
                        "content": "A source-verified advisory about nutrient deficiency.",
                        "source_name": "Agricultural University", "source_url": "https://example.org/advisory/1",
                        "source_license": "Permission confirmed", "category": "fertilizer"
                    })
                    self.assertEqual(created.status_code, 201, created.text)
                    created_body = created.json()
                    self.assertEqual(created_body["verification_status"], "unverified")
                    hidden = client.post("/api/search", json={"query": "पत्ते पीले हैं", "language": "hi"})
                    self.assertEqual(hidden.json()["results"], [])
                    item = {
                        "id": "reviewed-test-advisory", "crop": "wheat", "topic": "leaf yellowing",
                        "language": "en", "content": "A source-verified advisory about nutrient deficiency.",
                        "source_name": "Agricultural University", "source_url": "https://example.org/advisory/1",
                        "source_license": "Not stated", "category": "fertilizer", "metadata": {},
                    }
                    knowledge_store.add_advisory(item, vector, verification_status="source_verified")
                    rebuild_index()
                    found = client.post("/api/search", json={"query": "पत्ते पीले हैं", "language": "hi"})
                    self.assertEqual(found.status_code, 200, found.text)
                    self.assertEqual(found.json()["results"][0]["source_license"], "Not stated")
                    self.assertEqual(found.json()["results"][0]["verification_status"], "source_verified")
                    self.assertEqual(found.json()["results"][0]["relevance"], 1.0)

    def test_auth_error_is_not_retried_and_response_is_redacted(self):
        class Response:
            status_code = 401
            text = '{"error":"invalid token secret-test-token"}'

        class Client:
            calls = 0
            async def __aenter__(self): return self
            async def __aexit__(self, *args): return None
            async def post(self, *args, **kwargs):
                self.calls += 1
                return Response()

        client = Client()
        with patch("app.core.config.PARAM2_API_URL", "https://api.bharatgen.com/v1/embeddings"), \
             patch("app.core.config.BHARATGEN_API_KEY", "secret-test-token"), \
             patch("app.services.param2_service.httpx.AsyncClient", return_value=client):
            with self.assertRaises(Param2Error) as caught:
                import asyncio
                asyncio.run(Param2Service()._post({"input": ["test"]}))
        self.assertEqual(client.calls, 1)
        self.assertNotIn("secret-test-token", str(caught.exception))

    def test_service_unavailable_uses_bounded_retries(self):
        class Response:
            status_code = 503
            text = "temporarily unavailable"

        class Client:
            calls = 0
            async def __aenter__(self): return self
            async def __aexit__(self, *args): return None
            async def post(self, *args, **kwargs):
                self.calls += 1
                return Response()

        client = Client()
        with patch("app.core.config.PARAM2_API_URL", "https://api.bharatgen.com/v1/embeddings"), \
             patch("app.core.config.BHARATGEN_API_KEY", "test-token"), \
             patch("app.services.param2_service.httpx.AsyncClient", return_value=client), \
             patch("app.services.param2_service.asyncio.sleep", new=AsyncMock()):
            with self.assertRaises(Param2Error):
                import asyncio
                asyncio.run(Param2Service()._post({"input": ["test"]}))
        self.assertEqual(client.calls, 3)


if __name__ == "__main__":
    unittest.main()
