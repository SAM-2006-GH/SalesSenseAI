from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

UPLOADS = BASE_DIR / "uploads"
UPLOADS.mkdir(parents=True, exist_ok=True)