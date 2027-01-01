# SERA AI Architecture
- Entry: `app.py` (gunicorn `app:app`) — chat brain, Gemini SDK primary,
  free-provider fallback, local brain, rate limit, security headers.
- `sera_v3.py` — auth (hashed passwords, sessions, CSRF), SQLAlchemy models
  (SQLite local / PostgreSQL via DATABASE_URL), conversations, uploads
  (CSV/Excel/PDF/DOCX), research citations, projects/library/usage.
- `sera/` package — config + security helpers (Phase 2 extraction, tested).
- Frontend: `templates/index.html`, `static/style.css`, `static/js/ui.js`
  (drawer failsafe) + `static/script.js`. White-lavender, mobile drawer.
- Deploy: Render free web service + free PostgreSQL (`render.yaml`).
  Health: `/api/health`. Env: SECRET_KEY, DATABASE_URL, GEMINI_API_KEY,
  GEMINI_MODEL. Free tier: cold start 50s+, DB expiry — see database-backup.md.
