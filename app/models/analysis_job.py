import enum
import uuid
from datetime import datetime

from sqlalchemy import JSON, DateTime, Enum, Float, Index, String, Text, Uuid, func
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class AnalysisJobStatus(str, enum.Enum):
    queued = "queued"
    preprocessing = "preprocessing"
    period_search = "period_search"
    classifying = "classifying"
    characterizing = "characterizing"
    completed = "completed"
    failed = "failed"


class PredictionLabel(str, enum.Enum):
    planet = "planet"
    false_positive = "false_positive"
    background = "background"
    unknown = "unknown"


class AnalysisJob(Base):
    __tablename__ = "analysis_jobs"

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    owner_id: Mapped[uuid.UUID | None] = mapped_column(Uuid(as_uuid=True), nullable=True, index=True)

    kic_id: Mapped[str | None] = mapped_column(String(32), nullable=True, index=True)
    source_type: Mapped[str] = mapped_column(String(24), nullable=False)
    original_filename: Mapped[str | None] = mapped_column(String(255), nullable=True)
    raw_file_path: Mapped[str | None] = mapped_column(Text, nullable=True)

    status: Mapped[AnalysisJobStatus] = mapped_column(
        Enum(AnalysisJobStatus, name="analysis_job_status"),
        nullable=False,
        default=AnalysisJobStatus.queued,
        index=True,
    )
    prediction_label: Mapped[PredictionLabel] = mapped_column(
        Enum(PredictionLabel, name="prediction_label"),
        nullable=False,
        default=PredictionLabel.unknown,
    )
    confidence_score: Mapped[float | None] = mapped_column(Float, nullable=True)

    orbital_period_days: Mapped[float | None] = mapped_column(Float, nullable=True)
    transit_depth_ppm: Mapped[float | None] = mapped_column(Float, nullable=True)
    transit_duration_hours: Mapped[float | None] = mapped_column(Float, nullable=True)
    planet_radius_earth: Mapped[float | None] = mapped_column(Float, nullable=True)

    preprocessing_summary: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    model_outputs: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    plot_assets: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


Index("ix_analysis_jobs_created_status", AnalysisJob.created_at, AnalysisJob.status)
