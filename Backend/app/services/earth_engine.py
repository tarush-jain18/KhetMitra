"""
app/services/earth_engine.py

Initialization strategy
-----------------------
1. Check EARTH_ENGINE_CREDENTIALS env var.
   - Present and valid JSON  → write to a temp file, use it.
   - Present but invalid     → log a warning, fall through to local file.
   - Absent / empty          → fall through to local file.
2. Local file fallback       → app/credentials/earth_engine.json
3. service_account email     → always read from whichever credential file
                               is actually used (client_email field), so
                               EARTH_ENGINE_SERVICE_ACCOUNT env var is
                               optional and only used as a last resort.
4. All failures raise a RuntimeError with a clear message so the operator
   knows exactly what is wrong at startup.
"""

import json
import logging
import os
import tempfile

import ee
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)

_LOCAL_CREDENTIALS_PATH = "app/credentials/earth_engine.json"


class EarthEngineService:

    def __init__(self) -> None:
        credential_path, source = self._resolve_credential_path()
        service_account = self._resolve_service_account(credential_path)

        logger.info(
            "Earth Engine initializing source=%s service_account=%s",
            source,
            service_account,
        )

        try:
            credentials = ee.ServiceAccountCredentials(
                service_account,
                credential_path,
            )
            ee.Initialize(credentials)
            logger.info("Earth Engine initialized successfully source=%s", source)
        except Exception as exc:
            raise RuntimeError(
                f"Earth Engine initialization failed (source={source}): {exc}"
            ) from exc

    # ------------------------------------------------------------------
    # Credential resolution
    # ------------------------------------------------------------------

    @staticmethod
    def _resolve_credential_path() -> tuple[str, str]:
        """
        Return (path_to_credential_file, source_label).

        Tries env-var JSON first, then local file.
        Never raises — falls through to local file on any env-var problem.
        """
        raw_env = os.getenv("EARTH_ENGINE_CREDENTIALS", "").strip()

        # ── Attempt 1: env var ──────────────────────────────────────────
        if raw_env:
            try:
                parsed = json.loads(raw_env)
            except json.JSONDecodeError as exc:
                logger.warning(
                    "EARTH_ENGINE_CREDENTIALS is set but contains invalid JSON "
                    "(%s) — falling back to local file.",
                    exc,
                )
                parsed = None

            if parsed is not None:
                try:
                    tmp = tempfile.NamedTemporaryFile(
                        mode="w",
                        suffix=".json",
                        delete=False,
                        encoding="utf-8",
                    )
                    json.dump(parsed, tmp)
                    tmp.flush()
                    tmp.close()
                    logger.info(
                        "Using EARTH_ENGINE_CREDENTIALS env var (temp file: %s)",
                        tmp.name,
                    )
                    return tmp.name, "env:EARTH_ENGINE_CREDENTIALS"
                except OSError as exc:
                    logger.warning(
                        "Could not write temp credential file (%s) "
                        "— falling back to local file.",
                        exc,
                    )
        else:
            logger.info(
                "EARTH_ENGINE_CREDENTIALS not set or empty — using local file."
            )

        # ── Attempt 2: local file ───────────────────────────────────────
        if not os.path.exists(_LOCAL_CREDENTIALS_PATH):
            raise RuntimeError(
                f"Earth Engine credential file not found: {_LOCAL_CREDENTIALS_PATH}\n"
                "Set the EARTH_ENGINE_CREDENTIALS environment variable "
                "or place a service-account key at that path."
            )

        logger.info("Using local credential file: %s", _LOCAL_CREDENTIALS_PATH)
        return _LOCAL_CREDENTIALS_PATH, f"file:{_LOCAL_CREDENTIALS_PATH}"

    @staticmethod
    def _resolve_service_account(credential_path: str) -> str:
        """
        Read client_email from the credential file.
        Falls back to EARTH_ENGINE_SERVICE_ACCOUNT env var if the file
        cannot be parsed (should never happen after _resolve_credential_path,
        but kept as a safety net).
        """
        try:
            with open(credential_path, encoding="utf-8") as fh:
                data = json.load(fh)
            email = data.get("client_email", "").strip()
            if email:
                return email
            logger.warning(
                "client_email missing in credential file %s", credential_path
            )
        except (OSError, json.JSONDecodeError) as exc:
            logger.warning(
                "Could not read client_email from %s: %s", credential_path, exc
            )

        # Last resort: explicit env var
        env_account = os.getenv("EARTH_ENGINE_SERVICE_ACCOUNT", "").strip()
        if env_account:
            logger.info(
                "Using EARTH_ENGINE_SERVICE_ACCOUNT env var: %s", env_account
            )
            return env_account

        raise RuntimeError(
            "Could not determine Earth Engine service account email.\n"
            "Ensure the credential JSON contains 'client_email' or set "
            "EARTH_ENGINE_SERVICE_ACCOUNT."
        )

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def get_crop_health(self, latitude: float, longitude: float) -> dict:
        """
        Return NDVI and a qualitative crop-health label for the given point.

        Returns a dict with keys 'ndvi' and 'crop_health', or
        {'status': 'No satellite data available'} when imagery is absent.
        """
        point = ee.Geometry.Point([longitude, latitude])
        area  = point.buffer(100).bounds()

        image = (
            ee.ImageCollection("COPERNICUS/S2_SR_HARMONIZED")
            .filterBounds(area)
            .filterDate("2025-01-01", "2026-12-31")
            .filter(ee.Filter.lt("CLOUDY_PIXEL_PERCENTAGE", 20))
            .sort("system:time_start", False)
            .first()
        )

        ndvi = image.normalizedDifference(["B8", "B4"]).rename("NDVI")

        ndvi_value = (
            ndvi.reduceRegion(
                reducer=ee.Reducer.mean(),
                geometry=area,
                scale=10,
            )
            .get("NDVI")
            .getInfo()
        )

        if ndvi_value is None:
            logger.warning(
                "No NDVI data for lat=%.4f lon=%.4f", latitude, longitude
            )
            return {"status": "No satellite data available"}

        if ndvi_value > 0.7:
            health = "Excellent"
        elif ndvi_value > 0.5:
            health = "Healthy"
        elif ndvi_value > 0.3:
            health = "Moderate"
        else:
            health = "Poor"

        result = {"ndvi": round(ndvi_value, 3), "crop_health": health}
        logger.info(
            "Crop health lat=%.4f lon=%.4f ndvi=%.3f health=%s",
            latitude, longitude, ndvi_value, health,
        )
        return result


earth_engine_service = EarthEngineService()