<div align="center">
💜
# SERA AI
### Premium AI chatbot — Python Flask + modern purple glass UI
**Live:** https://sera-ai-assistant.onrender.com
</div>

## Features
- Premium dark-purple glass UI, sidebar, suggestion chips, typing indicator, markdown + code blocks, copy button, chat history
- Voice input/output (Web Speech API, Chrome)
- Local brain: greetings/Tanglish, coding templates, GK, math (safe AST), tasks/notes, jokes, study/interview/resume help — always replies instantly, even for "hi"
- Free LLM: Pollinations text API (no key) with 14s timeout + local fallback. **Honest:** free API can rate-limit/be busy; it is not Muse-level. Set `OPENAI_API_KEY` env on Render for full LLM power.
- Cold-start handling: health ping, typing state, auto-retry (Render free spins down)

## Run
```bash
pip install -r requirements.txt
python app.py   # http://127.0.0.1:5000
python -m pytest tests/ -v
```
Render: build `pip install -r requirements.txt gunicorn`, start `gunicorn app:app --bind 0.0.0.0:$PORT`

Built by **Marripelli Sai Siddartha** · github.com/saisiddartha21
