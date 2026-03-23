"""
FastAPI application for Pneumonia Detection API.
Provides endpoints for image prediction, stats, and model info.
"""

import os
import time
import uuid
import logging
from collections import defaultdict
from typing import Any

from dotenv import load_dotenv  # type: ignore[import-not-found]
from fastapi import FastAPI, File, UploadFile, Request, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.model import PneumoniaModel
from app.schemas import (
    PredictionResponse,
    StatsResponse,
    ModelInfoResponse,
    ErrorResponse,
)
from app.utils import validate_image

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger: logging.Logger = logging.getLogger("pneumonia-api")

# ── App setup ──────────────────────────────────────────────────────────────────

app: FastAPI = FastAPI(
    title="PneumoScan AI — Pneumonia Detection API",
    description="AI-powered chest X-ray analysis for pneumonia detection",
    version="1.0.0",
)

# ── CORS ───────────────────────────────────────────────────────────────────────

env: str = os.getenv("ENV", "development")
allowed_origins: list[str] = (
    ["*"]
    if env == "development"
    else os.getenv("ALLOWED_ORIGINS", "http://localhost:3000").split(",")
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Global state ───────────────────────────────────────────────────────────────

model: PneumoniaModel = PneumoniaModel()

stats: dict[str, Any] = {
    "total_predictions": 0,
    "pneumonia_count": 0,
    "normal_count": 0,
    "total_confidence": 0.0,
}

# Rate limiting: dict of IP -> list of request timestamps
rate_limit_store: dict[str, list[float]] = defaultdict(list)
RATE_LIMIT_MAX: int = int(os.getenv("RATE_LIMIT_MAX", "10"))
RATE_LIMIT_WINDOW: int = int(os.getenv("RATE_LIMIT_WINDOW", "60"))  # seconds


# ── Middleware ─────────────────────────────────────────────────────────────────

@app.middleware("http")
async def request_logging_middleware(request: Request, call_next):
    """Log every request and add a unique request ID header."""
    request_id: str = str(uuid.uuid4())
    start: float = time.time()

    logger.info(
        "→ %s %s [%s]",
        request.method,
        request.url.path,
        request_id,
    )

    response = await call_next(request)
    elapsed_ms: float = (time.time() - start) * 1000

    response.headers["X-Request-ID"] = request_id
    logger.info(
        "← %s %s %d (%.1fms) [%s]",
        request.method,
        request.url.path,
        response.status_code,
        elapsed_ms,
        request_id,
    )

    return response


# ── Rate limiting helper ───────────────────────────────────────────────────────

def _check_rate_limit(client_ip: str) -> None:
    """
    Simple in-memory rate limiter.
    Raises HTTPException 429 if the IP exceeds the limit.
    """
    now: float = time.time()
    # Clean old entries
    rate_limit_store[client_ip] = [
        ts for ts in rate_limit_store[client_ip] if now - ts < RATE_LIMIT_WINDOW
    ]
    if len(rate_limit_store[client_ip]) >= RATE_LIMIT_MAX:
        raise HTTPException(
            status_code=429,
            detail=(
                f"Rate limit exceeded. Maximum {RATE_LIMIT_MAX} requests "
                f"per {RATE_LIMIT_WINDOW} seconds. Please wait and try again."
            ),
        )
    rate_limit_store[client_ip].append(now)


# ── Startup event ──────────────────────────────────────────────────────────────

@app.on_event("startup")
async def startup_event() -> None:
    """Load the ML model on application startup."""
    logger.info("Starting PneumoScan AI API...")
    model.load()
    mode_label: str = "MOCK" if model.mock_mode else "PRODUCTION"
    logger.info(f"Model loaded in {mode_label} mode.")
    logger.info("API ready to accept requests.")


# ── Exception handler ─────────────────────────────────────────────────────────

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """Catch-all exception handler returning JSON error responses."""
    logger.error("Unhandled exception on %s: %s", request.url.path, str(exc))
    return JSONResponse(
        status_code=500,
        content=ErrorResponse(
            error="Internal Server Error",
            detail="An unexpected error occurred. Please try again later.",
        ).model_dump(),
    )


# ── Routes ─────────────────────────────────────────────────────────────────────

@app.get("/", tags=["Health"])
async def health_check() -> dict[str, str]:
    """Health check endpoint."""
    return {
        "status": "healthy",
        "service": "PneumoScan AI API",
        "version": "1.0.0",
    }


@app.post(
    "/api/predict",
    response_model=PredictionResponse,
    responses={400: {"model": ErrorResponse}, 429: {"model": ErrorResponse}},
    tags=["Prediction"],
)
async def predict(request: Request, file: UploadFile = File(...)) -> PredictionResponse:
    """
    Analyze a chest X-ray image for pneumonia detection.

    Accepts JPEG or PNG images up to 10MB.
    Returns classification label, confidence scores, and Grad-CAM heatmap.
    """
    # Rate limiting
    client_ip: str = request.client.host if request.client else "unknown"
    _check_rate_limit(client_ip)

    # Validate image
    try:
        image = await validate_image(file)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    # Run prediction
    start_time: float = time.time()
    try:
        result: dict = model.predict(image)
    except Exception as e:
        logger.error("Prediction error: %s", str(e))
        raise HTTPException(
            status_code=500,
            detail="An error occurred during image analysis. Please try again.",
        )

    processing_time_ms: float = round((time.time() - start_time) * 1000, 2)

    # Update stats
    stats["total_predictions"] += 1
    stats["total_confidence"] += result["confidence"]
    if result["label"] == "PNEUMONIA":
        stats["pneumonia_count"] += 1
    else:
        stats["normal_count"] += 1

    return PredictionResponse(
        label=result["label"],
        confidence=result["confidence"],
        normal_prob=result["normal_prob"],
        pneumonia_prob=result["pneumonia_prob"],
        heatmap_base64=result["heatmap_base64"],
        processing_time_ms=processing_time_ms,
    )


@app.get(
    "/api/stats",
    response_model=StatsResponse,
    tags=["Statistics"],
)
async def get_stats() -> StatsResponse:
    """
    Get aggregated prediction statistics.
    Stats are stored in memory and reset on server restart.
    """
    total: int = stats["total_predictions"]
    avg_conf: float = (
        round(stats["total_confidence"] / total, 4) if total > 0 else 0.0
    )

    return StatsResponse(
        total_predictions=total,
        pneumonia_count=stats["pneumonia_count"],
        normal_count=stats["normal_count"],
        average_confidence=avg_conf,
    )


@app.get(
    "/api/model-info",
    response_model=ModelInfoResponse,
    tags=["Model"],
)
async def get_model_info() -> ModelInfoResponse:
    """Return information about the currently loaded model."""
    return ModelInfoResponse(
        model_name=model.model_name,
        version=model.version,
        input_shape=[224, 224, 3],
        classes=["NORMAL", "PNEUMONIA"],
        mock_mode=model.mock_mode,
    )
