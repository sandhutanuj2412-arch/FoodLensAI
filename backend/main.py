"""
FoodLens AI — Phase 3: Backend API Integration
FastAPI Backend for Indian Food Classification and Single-Image Inference.
"""

from contextlib import asynccontextmanager
import io
import json
import logging
import os
from pathlib import Path
from typing import List, Optional

# Ensure KERAS_HOME and MPLCONFIGDIR have writable fallback paths before importing TensorFlow/Keras
if "KERAS_HOME" not in os.environ:
    os.environ["KERAS_HOME"] = "/tmp/keras"
if "MPLCONFIGDIR" not in os.environ:
    os.environ["MPLCONFIGDIR"] = "/tmp/matplotlib"

from fastapi import FastAPI, File, HTTPException, UploadFile, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import numpy as np
from pydantic import BaseModel, Field
import tensorflow as tf
from tensorflow.keras.applications.mobilenet_v2 import preprocess_input

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)
logger = logging.getLogger("foodlens_backend")

# Base directory (project root)
BASE_DIR = Path(__file__).resolve().parent.parent
DEFAULT_MODEL_PATH = BASE_DIR / "models" / "foodlens_mobilenetv2_best.keras"
CANDIDATE_CLASS_INDICES = [
    BASE_DIR / "models" / "class_indices.json",
    BASE_DIR / "data" / "processed" / "class_indices.json",
]

# Supported image formats and max upload size (15 MB)
ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".bmp"}
MAX_FILE_SIZE_BYTES = 15 * 1024 * 1024


def load_model_and_classes():
    """Loads the MobileNetV2 model and class mapping at application startup."""
    model_path = Path(os.getenv("FOODLENS_MODEL_PATH", str(DEFAULT_MODEL_PATH)))
    if not model_path.exists():
        raise FileNotFoundError(f"Model file not found at: {model_path}")

    # Load class indices
    class_indices_path = None
    for candidate in CANDIDATE_CLASS_INDICES:
        if candidate.exists():
            class_indices_path = candidate
            break

    if not class_indices_path or not class_indices_path.exists():
        raise FileNotFoundError(f"Could not locate class_indices.json in models/ or data/processed/")

    with open(class_indices_path, "r", encoding="utf-8") as f:
        class_to_idx = json.load(f)

    # Invert to map index -> class_name
    idx_to_class = {int(v): k for k, v in class_to_idx.items()}

    logger.info(f"Loading trained MobileNetV2 model from {model_path}...")
    model = tf.keras.models.load_model(
        str(model_path),
        custom_objects={"preprocess_input": preprocess_input},
    )
    logger.info(f"Model loaded successfully. Total classes: {len(idx_to_class)}")

    return model, class_to_idx, idx_to_class


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan context manager to load model and resources once on startup."""
    try:
        model, class_to_idx, idx_to_class = load_model_and_classes()
        app.state.model = model
        app.state.class_to_idx = class_to_idx
        app.state.idx_to_class = idx_to_class
        app.state.is_ready = True
        logger.info("FastAPI backend initialized and model is ready for inference.")
    except Exception as exc:
        logger.error(f"Failed to initialize model during startup: {exc}")
        app.state.model = None
        app.state.class_to_idx = {}
        app.state.idx_to_class = {}
        app.state.is_ready = False

    yield

    logger.info("Shutting down FoodLens AI backend.")


# Initialize FastAPI application
app = FastAPI(
    title="FoodLens AI — Food Classification API",
    description="High-performance transfer learning API for classifying 30 Indian food categories using MobileNetV2.",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS configuration: Allow specific frontend development origins
# Avoid unrestricted origins in production; configurable via FOODLENS_CORS_ORIGINS
DEFAULT_ALLOWED_ORIGINS = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "http://localhost:8080",
    "http://127.0.0.1:8080",
    "http://localhost:5500",
    "http://127.0.0.1:5500",
]
env_origins = os.getenv("FOODLENS_CORS_ORIGINS")
allowed_origins = (
    [orig.strip() for orig in env_origins.split(",") if orig.strip()]
    if env_origins
    else DEFAULT_ALLOWED_ORIGINS
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["*"],
)


# Mount static frontend files if directory exists
FRONTEND_DIR = BASE_DIR / "frontend"
if FRONTEND_DIR.exists():
    app.mount("/app", StaticFiles(directory=str(FRONTEND_DIR), html=True), name="frontend")


# Pydantic Schemas
class HealthResponse(BaseModel):
    status: str = Field(..., example="healthy")
    model_loaded: bool = Field(..., example=True)
    num_classes: int = Field(..., example=30)
    version: str = Field(..., example="1.0.0")


class PredictionCandidate(BaseModel):
    rank: int = Field(..., example=1)
    class_name: str = Field(..., example="biryani")
    confidence: float = Field(..., example=0.9542)
    confidence_percentage: float = Field(..., example=95.42)


class PredictResponse(BaseModel):
    success: bool = Field(..., example=True)
    predicted_food: str = Field(..., example="biryani")
    confidence_percentage: float = Field(..., example=95.42)
    top_predictions: List[PredictionCandidate]
    filename: Optional[str] = Field(None, example="sample_biryani.jpg")


@app.get("/", tags=["General"])
async def root():
    """Root endpoint providing service information and links."""
    return {
        "service": "FoodLens AI Classification API",
        "version": "1.0.0",
        "frontend_ui": "/app",
        "documentation": "/docs",
        "health_check": "/health",
        "predict_endpoint": "/predict",
    }


@app.get(
    "/health",
    response_model=HealthResponse,
    tags=["Health"],
    summary="Check API and Model Health Status",
)
async def health_check():
    """Returns the operational status of the API and whether the vision model is loaded."""
    if not getattr(app.state, "is_ready", False) or app.state.model is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail={
                "status": "unhealthy",
                "model_loaded": False,
                "message": "Model checkpoint not loaded or failed during startup.",
            },
        )

    return HealthResponse(
        status="healthy",
        model_loaded=True,
        num_classes=len(app.state.idx_to_class),
        version="1.0.0",
    )


@app.post(
    "/predict",
    response_model=PredictResponse,
    tags=["Inference"],
    summary="Predict Indian Food Category from Uploaded Image",
)
async def predict(file: UploadFile = File(...)):
    """
    Accepts an uploaded food image file (JPEG, PNG, WEBP, BMP),
    applies the MobileNetV2 preprocessing pipeline,
    and returns top-1 and top-3 predicted food categories with confidence percentages.
    """
    # 1. Verify model readiness
    if not getattr(app.state, "is_ready", False) or app.state.model is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Model is not ready for inference. Please check server logs.",
        )

    # 2. Validate filename and extension
    filename = file.filename or "unknown_image"
    file_ext = Path(filename).suffix.lower()
    if file_ext and file_ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unsupported image extension '{file_ext}'. Allowed formats: {', '.join(sorted(ALLOWED_EXTENSIONS))}",
        )

    # 3. Read image contents into memory
    contents = await file.read()
    if not contents or len(contents) == 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Uploaded file is empty (0 bytes). Please upload a valid image file.",
        )

    if len(contents) > MAX_FILE_SIZE_BYTES:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"Image file exceeds maximum allowable size of {MAX_FILE_SIZE_BYTES // (1024 * 1024)} MB.",
        )

    # 4. Decode and preprocess image matching the exact pipeline:
    # 224x224 RGB, float32 [0, 255], batch shape (1, 224, 224, 3)
    try:
        img = tf.keras.utils.load_img(
            io.BytesIO(contents),
            target_size=(224, 224),
            color_mode="rgb",
        )
        img_array = tf.keras.utils.img_to_array(img)
        img_batch = np.expand_dims(img_array, axis=0)
    except Exception as exc:
        logger.warning(f"Failed to decode image '{filename}': {exc}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Corrupted or invalid image format. Unable to process image: {str(exc)}",
        )

    # 5. Run model prediction
    try:
        probabilities = app.state.model.predict(img_batch, verbose=0)[0]
    except Exception as exc:
        logger.error(f"Inference error on image '{filename}': {exc}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"An error occurred during model prediction: {str(exc)}",
        )

    # 6. Extract top-3 predictions using idx_to_class
    top_3_indices = np.argsort(probabilities)[::-1][:3]
    top_predictions: List[PredictionCandidate] = []

    for rank, idx in enumerate(top_3_indices, start=1):
        class_name = app.state.idx_to_class.get(int(idx), f"class_{idx}")
        conf = float(probabilities[idx])
        top_predictions.append(
            PredictionCandidate(
                rank=rank,
                class_name=class_name,
                confidence=round(conf, 4),
                confidence_percentage=round(conf * 100, 2),
            )
        )

    top_result = top_predictions[0]

    return PredictResponse(
        success=True,
        predicted_food=top_result.class_name,
        confidence_percentage=top_result.confidence_percentage,
        top_predictions=top_predictions,
        filename=filename,
    )
