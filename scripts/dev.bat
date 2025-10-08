@echo off
REM Start FastAPI dev server (ensure virtual env is active or use poetry run)
poetry run uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
