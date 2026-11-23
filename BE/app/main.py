"""Entrypoint cho Uvicorn: app.main:app."""

from app.di.container import create_app

app = create_app()
