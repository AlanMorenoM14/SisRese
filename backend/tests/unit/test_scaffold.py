"""Minimal smoke test verifying the initial FastAPI scaffold."""

from app.main import app


def test_app_scaffold_metadata() -> None:
    """Ensure the base FastAPI app instance initializes cleanly."""
    assert app.title == "SisRese API"
