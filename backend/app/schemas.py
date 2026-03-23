"""
Pydantic schemas for the pneumonia detection API.
"""

from pydantic import BaseModel, Field


class PredictionResponse(BaseModel):
    """Response schema for prediction endpoint."""
    label: str = Field(..., description="Prediction label: 'PNEUMONIA' or 'NORMAL'")
    confidence: float = Field(..., description="Confidence score (0-1)")
    normal_prob: float = Field(..., description="Probability of normal classification")
    pneumonia_prob: float = Field(..., description="Probability of pneumonia classification")
    heatmap_base64: str = Field(..., description="Grad-CAM heatmap as base64 PNG string")
    processing_time_ms: float = Field(..., description="Processing time in milliseconds")


class StatsResponse(BaseModel):
    """Response schema for stats endpoint."""
    total_predictions: int = Field(0, description="Total number of predictions made")
    pneumonia_count: int = Field(0, description="Number of pneumonia predictions")
    normal_count: int = Field(0, description="Number of normal predictions")
    average_confidence: float = Field(0.0, description="Average confidence across all predictions")


class ModelInfoResponse(BaseModel):
    """Response schema for model info endpoint."""
    model_name: str = Field(..., description="Name of the loaded model")
    version: str = Field(..., description="Model version")
    input_shape: list[int] = Field(..., description="Expected input image shape")
    classes: list[str] = Field(..., description="Classification classes")
    mock_mode: bool = Field(..., description="Whether running in mock mode")


class ErrorResponse(BaseModel):
    """Response schema for error responses."""
    error: str = Field(..., description="Error type")
    detail: str = Field(..., description="Detailed error message")
