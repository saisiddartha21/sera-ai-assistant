"""Environment-driven configuration. Secrets come from env only."""
import os

def gemini_model():
    return os.environ.get("GEMINI_MODEL", "gemini-2.5-flash")

def is_production():
    return bool(os.environ.get("RENDER") or os.environ.get("DATABASE_URL"))

MAX_CONTENT_LENGTH = 5 * 1024 * 1024 + 65536
RATE_LIMIT = 30          # requests per window per IP (chat)
RATE_WINDOW = 60         # seconds
MESSAGE_MAX_CHARS = 2000
