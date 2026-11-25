"""Entrypoint cho Uvicorn: application.main:app."""

from application.di.ket_noi import create_app

app = create_app()
