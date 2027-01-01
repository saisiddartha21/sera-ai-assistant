"""SERA AI package (Phase 2 engineering upgrade).

Incremental restructure: app.py remains the production entry point
(gunicorn app:app) and sera_v3.py keeps auth/DB/uploads, while shared
config/security helpers live here so they can be tested and reused.
"""
__version__ = "3.6"
