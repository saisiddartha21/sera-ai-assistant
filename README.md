<div align="center">

# 🤖 SERA AI Assistant

### A completed personal assistant web app — Python Flask + HTML/CSS/JavaScript

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-000000?style=for-the-badge&logo=flask&logoColor=white)
![HTML5](https://img.shields.io/badge/HTML5-E34F26?style=for-the-badge&logo=html5&logoColor=white)
![CSS3](https://img.shields.io/badge/CSS3-1572B6?style=for-the-badge&logo=css3&logoColor=white)
![JavaScript](https://img.shields.io/badge/JavaScript-F7DF1E?style=for-the-badge&logo=javascript&logoColor=black)

</div>

> ✅ **Status: Completed.** SERA is a **rule-based** assistant — it does not use an external LLM/OpenAI API and needs no API key. Unknown questions get an honest fallback instead of a made-up answer.

## ✨ Features

| Feature | Example |
|:---|:---|
| 💬 Chat UI | Responsive chat with quick-action chips + dark mode |
| 🎤 Voice input/output | Browser Web Speech API (Chrome) — tap the mic and talk |
| 🧮 Calculator | `calculate 25*4+10` → safe AST-based evaluation, no `eval()` |
| ✅ Tasks / reminders | `add task study Python`, `show tasks`, `done 1` (saved to `data.json`) |
| 📝 Notes | `note my idea`, `show notes` |
| 🕐 Time & date | `what is the time`, `today` |
| 😄 Jokes & motivation | `tell me a joke`, `motivate me` |
| ❓ Help | `help` lists every command |

## 🖼️ Interface

A clean gradient chat window: header with theme toggle, message bubbles (user right / SERA left), quick-action chips (Help, Time, Calculate, My tasks, Joke, Motivate me), and an input bar with mic + send buttons. Fully responsive for mobile.

## 🛠️ Tech Stack

- **Backend:** Python · Flask (REST endpoint `/api/chat`, `/api/tasks`, `/api/health`)
- **Frontend:** HTML · CSS · JavaScript · Web Speech API
- **Storage:** JSON file · **Tests:** pytest

## ▶️ How to Run

```bash
git clone https://github.com/saisiddartha21/sera-ai-assistant.git
cd sera-ai-assistant
pip install -r requirements.txt
python app.py
# open http://127.0.0.1:5000
```

## 🧪 Tests

```bash
pip install pytest
python -m pytest tests/ -v
```

## 📁 Project Structure

```
sera-ai-assistant/
├── app.py                 # Flask backend + assistant logic
├── templates/index.html   # Chat UI
├── static/style.css       # Styling + dark mode
├── static/script.js       # Chat + voice input
├── tests/test_app.py      # pytest suite
├── requirements.txt
└── .gitignore
```

## 🚀 Future Upgrades

- [ ] Optional LLM API integration (with user's own key)
- [ ] Live weather via a free weather API
- [ ] User accounts + database storage
- [ ] Deploy a live demo

---

<div align="center">

**Built by [Marripelli Sai Siddartha](https://github.com/saisiddartha21)** · B.Tech CSE '27

[LinkedIn](https://linkedin.com/in/marripelli-sai-siddartha)

</div>
