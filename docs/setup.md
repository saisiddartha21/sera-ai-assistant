# SERA AI setup
1. `pip install -r requirements.txt`
2. Env: `GEMINI_API_KEY`, `GEMINI_MODEL=gemini-2.5-flash`, `DATABASE_URL` (Postgres; SQLite local fallback), `SECRET_KEY`, optional `SMTP_*` (docs/auth-email.md).
3. Run: `gunicorn app:app --bind 0.0.0.0:$PORT` (Render) or `python app.py` local.
4. Tests: `SERA_DISABLE_LLM=1 pytest tests -q`
Never commit secrets. DB backup: docs/database-backup.md. CI: docs/ci-manual.md.
