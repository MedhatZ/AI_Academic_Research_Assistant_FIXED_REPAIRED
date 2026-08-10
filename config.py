import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

_PLACEHOLDERS = {
    "",
    "your_api_key_here",
    "changeme",
    "sk-xxx",
    "sk-your-key",
}

OPENAI_API_KEY = (
    os.getenv("OPENAI_API_KEY", "").strip()
    or os.getenv("AGENTROUTER_API_KEY", "").strip()
)
if OPENAI_API_KEY.lower() in _PLACEHOLDERS or OPENAI_API_KEY.startswith("your_"):
    OPENAI_API_KEY = ""

OPENAI_BASE_URL = os.getenv("OPENAI_BASE_URL", "").strip()
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4.1-mini").strip() or "gpt-4.1-mini"
OPENAI_MODELS = [
    m.strip()
    for m in os.getenv("OPENAI_MODELS", OPENAI_MODEL).split(",")
    if m.strip()
]
if OPENAI_MODEL not in OPENAI_MODELS:
    OPENAI_MODELS.insert(0, OPENAI_MODEL)

OUTPUT_DIR = BASE_DIR / "output"
UPLOAD_DIR = BASE_DIR / "uploads"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
