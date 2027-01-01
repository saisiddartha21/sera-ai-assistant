"""Flask Blueprints (Phase 2.5). Core routes extracted from app.py;
auth/chat/upload routes remain in sera_v3.register for now (gradual)."""
from .core import core_bp
__all__ = ["core_bp"]
