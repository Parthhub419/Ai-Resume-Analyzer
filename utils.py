from __future__ import annotations

from pathlib import Path

UPLOADS_DIR = Path("uploads")


def ensure_uploads_dir() -> Path:
    UPLOADS_DIR.mkdir(parents=True, exist_ok=True)
    return UPLOADS_DIR


def save_uploaded_file(uploaded_file) -> Path:
    uploads_dir = ensure_uploads_dir()
    destination = uploads_dir / uploaded_file.name
    destination.write_bytes(uploaded_file.getbuffer())
    return destination
