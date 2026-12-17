# ISRO NRSC AI-Based Automated Agricultural Monitoring and Diagnostics System

## Overview
This project is an enterprise-grade AI-powered precision agriculture platform designed for the ISRO National Remote Sensing Centre (NRSC). It supports advanced GIS mapping, automated crop classification, disease detection, and yield estimation.

## Architecture
The system consists of the following core layers:
- **Frontend (Streamlit):** Interactive dashboards, GIS visualizations, and reporting tools.
- **Backend (FastAPI):** High-performance RESTful API, asynchronous task handling (Celery/Redis).
- **Data (PostgreSQL + PostGIS):** Centralized geospatial and relational data warehouse.
- **AI/GIS Engine:** PyTorch models and Google Earth Engine integrations for analytics.

## Folder Structure
- `frontend/` - Streamlit UI application.
- `backend/` - FastAPI backend server.
- `ai_engine/` - ML/DL models for inference and training.
- `gis_engine/` - Geospatial processing and Earth Engine workflows.
- `data_pipeline/` - Ingestion logic for Survey123 and GPS photos.
- `reporting/` - Automated PDF/DOCX report generators.
- `data/` - Local datasets (ignored in VCS).
- `tests/` - Unit and integration tests.
- `scripts/` - Utilities for deployment.

## Installation
1. Clone the repository.
2. Create a virtual environment: `python -m venv venv`
3. Activate the virtual environment: `venv\Scripts\activate` (Windows)
4. Install dependencies: `pip install -r requirements.txt`

## Environment Variables
Copy `.env.example` (or use `.env`) to set required configurations:
- `DATABASE_URL`
- `GEE_PROJECT_ID`
- `THEME_MODE`

## Running the Application
### Backend (FastAPI)
```bash
uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload
```
Check API docs at: http://localhost:8000/api/docs

### Frontend (Streamlit)
```bash
streamlit run frontend/app.py
```
Check UI at: http://localhost:8501
