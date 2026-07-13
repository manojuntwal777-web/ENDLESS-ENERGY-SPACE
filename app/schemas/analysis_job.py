from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field, model_validator

from app.models.analysis_job import AnalysisJobStatus, PredictionLabel


class AnalysisJobCreate(BaseModel):
    kic_id: str | None = Field(default=None, max_length=32)
    source_type: str = Field(default="kic_id", pattern="^(kic_id|fits_upload)$")
    pipeline_config: dict = Field(default_factory=dict)

    @model_validator(mode="after")
    def validate_input_source(self) -> "AnalysisJobCreate":
        if self.source_type == "kic_id" and not self.kic_id:
            raise ValueError("kic_id is required when source_type is kic_id")
        return self


class AnalysisJobUpdate(BaseModel):
    status: AnalysisJobStatus | None = None
    prediction_label: PredictionLabel | None = None
    confidence_score: float | None = Field(default=None, ge=0, le=1)
    orbital_period_days: float | None = Field(default=None, gt=0)
    transit_depth_ppm: float | None = Field(default=None, ge=0)
    transit_duration_hours: float | None = Field(default=None, ge=0)
    planet_radius_earth: float | None = Field(default=None, ge=0)
    preprocessing_summary: dict | None = None
    model_outputs: dict | None = None
    plot_assets: dict | None = None
    error_message: str | None = None


class AnalysisJobRead(BaseModel):
    id: UUID
    owner_id: UUID | None
    kic_id: str | None
    source_type: str
    original_filename: str | None
    status: AnalysisJobStatus
    prediction_label: PredictionLabel
    confidence_score: float | None
    created_at: datetime
    updated_at: datetime
    completed_at: datetime | None

    model_config = {"from_attributes": True}


class AnalysisJobResult(AnalysisJobRead):
    orbital_period_days: float | None
    transit_depth_ppm: float | None
    transit_duration_hours: float | None
    planet_radius_earth: float | None
    preprocessing_summary: dict | None
    model_outputs: dict | None
    plot_assets: dict | None
    error_message: str | None
