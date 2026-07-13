from uuid import UUID

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from sqlalchemy import desc, select
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.analysis_job import AnalysisJob, AnalysisJobStatus
from app.schemas.analysis_job import AnalysisJobCreate, AnalysisJobRead, AnalysisJobResult
from app.services.pipeline_queue import enqueue_analysis

router = APIRouter(prefix="/analysis-jobs", tags=["analysis-jobs"])


@router.post("", response_model=AnalysisJobRead, status_code=status.HTTP_201_CREATED)
def create_analysis_job(payload: AnalysisJobCreate, db: Session = Depends(get_db)) -> AnalysisJob:
    job = AnalysisJob(
        kic_id=payload.kic_id,
        source_type=payload.source_type,
        preprocessing_summary={"pipeline_config": payload.pipeline_config},
    )
    db.add(job)
    db.commit()
    db.refresh(job)
    enqueue_analysis(job)
    return job


@router.post("/upload", response_model=AnalysisJobRead, status_code=status.HTTP_201_CREATED)
async def upload_fits_file(file: UploadFile = File(...), db: Session = Depends(get_db)) -> AnalysisJob:
    if not file.filename or not file.filename.lower().endswith((".fits", ".fit", ".fits.gz")):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Upload a Kepler/K2 FITS file")

    # Production code should stream this to object storage and persist the returned URI.
    job = AnalysisJob(
        source_type="fits_upload",
        original_filename=file.filename,
        raw_file_path=None,
        status=AnalysisJobStatus.queued,
    )
    db.add(job)
    db.commit()
    db.refresh(job)
    enqueue_analysis(job)
    return job


@router.get("", response_model=list[AnalysisJobRead])
def list_analysis_jobs(limit: int = 25, offset: int = 0, db: Session = Depends(get_db)) -> list[AnalysisJob]:
    stmt = select(AnalysisJob).order_by(desc(AnalysisJob.created_at)).limit(limit).offset(offset)
    return list(db.scalars(stmt).all())


@router.get("/{job_id}", response_model=AnalysisJobResult)
def get_analysis_job(job_id: UUID, db: Session = Depends(get_db)) -> AnalysisJob:
    job = db.get(AnalysisJob, job_id)
    if job is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Analysis job not found")
    return job


@router.delete("/{job_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_analysis_job(job_id: UUID, db: Session = Depends(get_db)) -> None:
    job = db.get(AnalysisJob, job_id)
    if job is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Analysis job not found")
    db.delete(job)
    db.commit()
    return None
