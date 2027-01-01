# Contributing to SERA AI
1. `python -m venv .venv && .venv/bin/pip install -r requirements.txt pytest`
2. Run tests: `SERA_DISABLE_LLM=1 .venv/bin/python -m pytest tests -q`
3. Never commit secrets/API keys; use `.env` locally, Render env in prod.
4. Small phases, preserve endpoints/design, add tests for fixes.
