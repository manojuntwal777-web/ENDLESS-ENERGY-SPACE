from app.models.analysis_job import AnalysisJob


def enqueue_analysis(job: AnalysisJob) -> None:
    """Hand off to Celery/RQ/Arq or a managed worker in production."""
    # The ML worker should run: ingestion -> preprocessing -> BLS -> CNN -> LSTM -> characterization.
    # Keeping this as a boundary makes the API responsive while GPU/CPU work happens elsewhere.
    return None
