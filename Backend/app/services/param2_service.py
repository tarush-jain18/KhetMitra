"""Param 2 Embedding client using BharatGen's documented vLLM API contract."""

import asyncio
import logging
import math
import re
from typing import Sequence
from urllib.parse import urlsplit

import httpx

from app.core import config

logger = logging.getLogger(__name__)
EXPECTED_DIMENSIONS = 2048
QUERY_INSTRUCTION = "Retrieve text based on user query."


class Param2NotConfigured(RuntimeError):
    pass


class Param2Error(RuntimeError):
    pass


class Param2Service:
    def __init__(self):
        self._cache: dict[tuple[str, str], list[float]] = {}
        self.last_http_status: int | None = None

    async def embed_query(self, text: str) -> list[float]:
        return await self._embed(text, QUERY_INSTRUCTION)

    async def embed_document(self, text: str) -> list[float]:
        return await self._embed(text, None)

    @staticmethod
    def _validate_config() -> None:
        url = config.PARAM2_API_URL
        problems = []
        if not url:
            problems.append("PARAM2_API_URL is missing")
            parsed = None
        else:
            parsed = urlsplit(url)
            if parsed.scheme != "https" or not parsed.netloc:
                problems.append("PARAM2_API_URL must be an HTTPS URL")
            if any(marker in parsed.netloc.casefold() for marker in ("placeholder", "documentation", "example")):
                problems.append("PARAM2_API_URL is a documentation placeholder")
        if config.BHARATGEN_API_KEY and url.strip() == config.BHARATGEN_API_KEY:
            problems.append("PARAM2_API_URL and BHARATGEN_API_KEY must be separate settings")
        if config.BHARATGEN_API_KEY and config.BHARATGEN_API_KEY.casefold().startswith("bearer "):
            problems.append("BHARATGEN_API_KEY must contain the raw key without a Bearer prefix")
        if config.BHARATGEN_API_KEY and any(char.isspace() for char in config.BHARATGEN_API_KEY):
            problems.append("BHARATGEN_API_KEY contains whitespace; check for accidental wrapping or newlines")
        if config.BHARATGEN_API_KEY and len(config.BHARATGEN_API_KEY) >= 2 and config.BHARATGEN_API_KEY[0] == config.BHARATGEN_API_KEY[-1] and config.BHARATGEN_API_KEY[0] in "\"'":
            problems.append("BHARATGEN_API_KEY contains quote characters; store only the raw key")
        if problems:
            raise Param2NotConfigured("Param 2 configuration incomplete: " + "; ".join(problems) + ".")

    @staticmethod
    def _safe_response_body(response: httpx.Response) -> str:
        body = response.text[:1000]
        if config.BHARATGEN_API_KEY:
            body = body.replace(config.BHARATGEN_API_KEY, "[REDACTED]")
        body = re.sub(r"(?i)(bearer\s+)[^\s\"']+", r"\1[REDACTED]", body)
        body = re.sub(r"(?i)(api[_ -]?key\s*[:=]\s*)[^,\s\"']+", r"\1[REDACTED]", body)
        return body.replace("\n", " ")

    async def _post(self, body: dict) -> dict:
        self._validate_config()
        headers = {"Content-Type": "application/json"}
        if not config.BHARATGEN_API_KEY:
            raise Param2NotConfigured("BHARATGEN_API_KEY is missing.")
        headers["Authorization"] = f"Bearer {config.BHARATGEN_API_KEY}"
        retry_statuses = {429, 500, 502, 503, 504}
        for attempt in range(3):
            try:
                async with httpx.AsyncClient(timeout=config.PARAM2_TIMEOUT_SECONDS) as client:
                    response = await client.post(config.PARAM2_API_URL, json=body, headers=headers)
            except httpx.TimeoutException as exc:
                if attempt < 2:
                    await asyncio.sleep(0.5 * (2 ** attempt))
                    continue
                logger.error("Param 2 request timed out after retries (%s).", type(exc).__name__)
                raise Param2Error("Param 2 request timed out after retries.") from None
            except httpx.RequestError as exc:
                logger.error("Param 2 connection failed (%s).", type(exc).__name__)
                raise Param2Error("Param 2 connection failed.") from None

            if response.status_code >= 400:
                self.last_http_status = response.status_code
                safe_body = self._safe_response_body(response)
                if response.status_code in retry_statuses and attempt < 2:
                    logger.warning("Param 2 transient HTTP %d; retry %d/2; response=%s",
                                   response.status_code, attempt + 1, safe_body)
                    await asyncio.sleep(0.5 * (2 ** attempt))
                    continue
                logger.error("Param 2 HTTP %d; response=%s", response.status_code, safe_body)
                raise Param2Error(f"Param 2 returned HTTP {response.status_code}: {safe_body}")
            self.last_http_status = response.status_code
            logger.info("Param 2 HTTP %d success.", response.status_code)
            try:
                return response.json()
            except ValueError:
                logger.error("Param 2 returned HTTP %d with a non-JSON response.", response.status_code)
                raise Param2Error(f"Param 2 returned HTTP {response.status_code} with invalid JSON.") from None
        raise Param2Error("Param 2 request failed after transient retries.")

    async def _embed(self, text: str, instruction: str | None) -> list[float]:
        self._validate_config()
        cache_key = (instruction or "document", text)
        if cache_key in self._cache:
            return self._cache[cache_key]
        body = {"model": "param2-embedding", "input": text}
        payload = await self._post(body)
        try:
            normalized = self._validate_vector(payload["data"][0]["embedding"])
        except (KeyError, IndexError, TypeError) as exc:
            raise Param2Error("Param 2 returned an unexpected embedding response schema.") from exc
        self._cache[cache_key] = normalized
        return normalized

    async def embed_documents(self, texts: Sequence[str]) -> list[list[float]]:
        # The verified hosted schema uses a single input string per request.
        vectors = []
        for text in texts:
            vectors.append(await self.embed_document(text))
        return vectors

    @staticmethod
    def _validate_vector(vector: Sequence[float]) -> list[float]:
        if len(vector) != EXPECTED_DIMENSIONS:
            raise Param2Error(f"Expected {EXPECTED_DIMENSIONS}-dimension embedding, received {len(vector)}.")
        values = [float(value) for value in vector]
        if not all(math.isfinite(value) for value in values):
            raise Param2Error("Param 2 returned a non-finite embedding value.")
        norm = math.sqrt(sum(value * value for value in values))
        if norm == 0:
            raise Param2Error("Param 2 returned a zero-length embedding.")
        return [value / norm for value in values]


param2_service = Param2Service()
