"""Shared helpers."""
import re
def clean_text(text, limit=2000):
    return re.sub(r"\s+", " ", str(text or "")).strip()[:limit]
def first_name(name):
    parts=str(name or "").strip().split()
    return parts[0] if parts else ""
