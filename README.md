# Exoplanet Detection Backend

Backend foundation for the ISRO BAH 2026 project: detection and characterization of exoplanets from noisy Kepler/K2 astronomical light curves.

## Chosen Stack

- Language/framework: Python 3.10+ with FastAPI
- Database: PostgreSQL
- ORM: SQLAlchemy 2.x
- Authentication direction: JWT bearer auth, to be attached to user/team-scoped routes
- ML worker direction: separate async worker for Lightkurve ingestion, wavelet denoising, BLS period search, CNN classification, LSTM refinement, and characterization

## Core Architecture

- API service: receives KIC IDs or FITS uploads, exposes job status and results
- PostgreSQL: stores users, uploaded files, analysis jobs, model predictions, and plot asset metadata
- Object storage: stores FITS files plus generated raw/denoised/phase-folded plot images
- ML worker: executes the long-running exoplanet pipeline outside the request thread
- Model registry: tracks CNN-LSTM model versions, metrics, and active deployment

## Core Schema

- `users`: scientist/admin accounts, email, password hash or OAuth subject, role
- `light_curve_sources`: KIC ID, mission, campaign/quarter, FITS URI, source metadata
- `analysis_jobs`: submission, current pipeline status, prediction label, confidence, orbital period, transit depth, duration, planet radius
- `preprocessing_runs`: sigma clipping settings, gap filling summary, wavelet parameters, noise statistics
- `period_candidates`: BLS candidate periods, epochs, scores
- `model_versions`: CNN/LSTM artifact path, training dataset, ROC-AUC, precision, recall
- `job_events`: audit trail for queued, preprocessing, period search, classifying, characterizing, completed, failed

## Primary API Route Map

- `GET /health`
- `POST /api/v1/auth/register`
- `POST /api/v1/auth/login`
- `GET /api/v1/users/me`
- `POST /api/v1/analysis-jobs` submit a KIC ID for automated Lightkurve ingestion
- `POST /api/v1/analysis-jobs/upload` upload a FITS light curve file
- `GET /api/v1/analysis-jobs` list analysis history
- `GET /api/v1/analysis-jobs/{job_id}` get status and characterization result
- `DELETE /api/v1/analysis-jobs/{job_id}` remove a job
- `GET /api/v1/analysis-jobs/{job_id}/plots/raw`
- `GET /api/v1/analysis-jobs/{job_id}/plots/denoised`
- `GET /api/v1/analysis-jobs/{job_id}/plots/phase-folded`
- `GET /api/v1/model-versions`
- `POST /api/v1/model-versions/activate`

## Run Locally

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
uvicorn app.main:app --reload
```

Open `http://127.0.0.1:8000/docs` for the generated API docs.

## Frontend Connection

The static frontend file is:

```text
C:\Users\choud\OneDrive\lokendra's project\iirs isro\home-preview.html
```

It calls the backend at:

```text
http://127.0.0.1:8000
```

Connected endpoints:

- `GET /health` checks whether the FastAPI service is online.
- `POST /api/v1/analysis-jobs` submits a KIC ID and creates an analysis job.
