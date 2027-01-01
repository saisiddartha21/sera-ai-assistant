<div align="center">
💜
# SERA AI
### AI companion — Python Flask + clean white-lavender UI (not React/Vite)
**Live:** https://sera-ai-assistant.onrender.com
</div>

## Features
- Clean white-lavender dashboard, ChatGPT-style mobile side drawer (hamburger), sidebar, typing indicator, markdown/code highlighting, copy/regenerate, persistent conversations
- Security: rate limit 30/min/IP, 2000-char message cap, 64KB payload cap, security headers/CSP, safe-calc exponent guard, per-browser anonymous task storage
- Real image generation (Pollinations), real uploads (CSV/Excel/PDF/DOCX), auth login/signup, Plans honest (Pro coming soon, no fake payment)
- Voice input/output (Web Speech API, Chrome)
- Local brain: greetings/Tanglish, coding templates, GK, math (safe AST), tasks/notes, jokes, study/interview/resume help — always replies instantly, even for "hi"
- **Gemini primary:** official `google-genai` SDK when `GEMINI_API_KEY` is set (model `GEMINI_MODEL`, default `gemini-2.5-flash`), streaming + DB conversation context + SERA personality. Without a key, free providers (Kilo/LLM7/Pollinations) + local brain fallback. **Honest:** free tiers can rate-limit/quota; friendly message shown, never fake.
- Cold-start handling: health ping, typing state, auto-retry (Render free spins down)

## Run
```bash
pip install -r requirements.txt
python app.py   # http://127.0.0.1:5000
python -m pytest tests/ -v
```
Render: `render.yaml` included; build `pip install -r requirements.txt`, start `gunicorn app:app --bind 0.0.0.0:$PORT`. Free tier spins down (50s+ cold start) and disk is ephemeral — conversations persist in PostgreSQL; free DB expires 31 Jan 2027 (docs/database-backup.md). Set `GEMINI_API_KEY` (free from aistudio.google.com/apikey) in Render Environment for Gemini; never commit/paste the key in chat. Without it free providers may rate-limit and user messages go to those third-party APIs.

Built by **Marripelli Sai Siddartha** · github.com/saisiddartha21

## v3.0
Auth (signup/login/logout, hashed passwords, sessions, CSRF), SQLAlchemy DB
(SQLite local / PostgreSQL via DATABASE_URL on Render), conversation persistence
+ search, SSE streaming endpoint, real uploads (CSV/Excel via Pandas, PDF/TXT
document summary + QA, images to library), research with web citations
(DuckDuckGo), projects/library/usage/notifications/plans (Pro coming soon, no
fake payment). Password recovery: token flow built; email provider not yet
configured, so reset links are not emailed (honest limitation).
Env: SECRET_KEY, DATABASE_URL, GEMINI_API_KEY, GEMINI_MODEL (optional, default gemini-2.5-flash), optional GROQ_API_KEY/OPENAI_API_KEY.

## Phase 2 engineering (v3.6)
`sera/` package (config/security helpers), `docs/architecture.md`, `docs/database-backup.md`, `.env.example`, `CONTRIBUTING.md`, GitHub Actions CI, `static/js/ui.js` module split, secure session cookie flags. Entry point remains `gunicorn app:app`.


## Engineering (Phase 2.5)
- Core routes are a Flask Blueprint (`sera/routes/core.py`); auth/chat/uploads still in `sera_v3.register` (gradual extraction, endpoints unchanged).
- Alembic migrations in `migrations/`; see `docs/database-backup.md` (prod: backup + `alembic stamp head` first).
- CI workflow file is at `.github/workflows/ci.yml` locally; GitHub App cannot push workflow files (403) — owner adds it manually via GitHub web UI (see audit report).
