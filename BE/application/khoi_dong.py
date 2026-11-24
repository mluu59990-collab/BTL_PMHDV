"""Entrypoint cho Uvicorn: application.khoi_dong:app."""

from application.di.ket_noi import create_app

app = create_app()
