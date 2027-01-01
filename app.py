"""SERA AI Assistant - Flask backend.

A rule-based personal assistant (no external AI API / no API key needed).
It honestly handles: greetings, time/date, calculator, tasks & reminders
(in-memory + JSON file), notes, jokes, motivational quotes, and help.
Unknown questions get a clear fallback instead of a fake answer.
"""
import ast
import json
import operator
import os
import random
import re
from datetime import datetime

from flask import Flask, jsonify, render_template, request

app = Flask(__name__)
DATA_FILE = os.path.join(os.path.dirname(__file__), "data.json")

JOKES = [
    "Why do programmers prefer dark mode? Because light attracts bugs!",
    "Why did the developer go broke? He used up all his cache.",
    "There are only 10 types of people: those who understand binary and those who don't.",
]
QUOTES = [
    "Small steps every day beat big plans someday.",
    "Consistency is what transforms average into excellence.",
    "First, solve the problem. Then, write the code.",
]

def load_data():
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, OSError):
            pass
    return {"tasks": [], "notes": []}

def save_data(data):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
       ast.Div: operator.truediv, ast.Pow: operator.pow, ast.Mod: operator.mod}

def safe_calc(expr):
    def ev(node):
        if isinstance(node, ast.Expression):
            return ev(node.body)
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return node.value
        if isinstance(node, ast.BinOp) and type(node.op) in OPS:
            return OPS[type(node.op)](ev(node.left), ev(node.right))
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
            return -ev(node.operand)
        raise ValueError("unsupported")
    return ev(ast.parse(expr, mode="eval"))

def reply(message):
    msg = message.strip().lower()
    data = load_data()
    if re.search(r"\b(hi|hello|hey|namaste)\b", msg):
        return "Hello! I'm SERA. Ask me for the time, a calculation, or say 'add task ...'. Type 'help' to see everything I can do."
    if "your name" in msg or "who are you" in msg:
        return "I'm SERA, a personal assistant web app built with Python (Flask) and JavaScript by Marripelli Sai Siddartha."
    if msg in ("help", "what can you do", "commands"):
        return ("I can: tell time/date • calculate (e.g. 'calculate 25*4+10') • "
                "add/list/complete tasks ('add task buy milk', 'show tasks', 'done 1') • "
                "save notes ('note my idea', 'show notes') • tell a joke • motivate you.")
    if "time" in msg:
        return "The time is " + datetime.now().strftime("%I:%M %p") + "."
    if "date" in msg or "today" in msg:
        return "Today is " + datetime.now().strftime("%A, %d %B %Y") + "."
    m = re.search(r"(?:calculate|calc|what is|compute)\s+([\d\s\+\-\*/\.\(\)%]+)", msg)
    if m:
        try:
            result = safe_calc(m.group(1).strip())
            return f"{m.group(1).strip()} = {result:g}" if isinstance(result, float) else f"= {result}"
        except Exception:
            return "Sorry, I couldn't calculate that. Try like: calculate 25*4+10"
    m = re.match(r"(?i)(?:add task|remind me to|task)\s+(.+)", message.strip())
    if m:
        data["tasks"].append({"text": m.group(1).strip(), "done": False})
        save_data(data)
        return f"Task added: {m.group(1).strip()} ✅ ({len(data['tasks'])} total)"
    if "show tasks" in msg or msg == "tasks":
        if not data["tasks"]:
            return "No tasks yet. Say 'add task ...' to add one."
        return "\n".join(f"{i+1}. {'✅' if t['done'] else '⬜'} {t['text']}" for i, t in enumerate(data["tasks"]))
    m = re.match(r"done\s+(\d+)", msg)
    if m and 1 <= int(m.group(1)) <= len(data["tasks"]):
        data["tasks"][int(m.group(1)) - 1]["done"] = True
        save_data(data)
        return "Marked done ✅ Great job!"
    m = re.match(r"(?i)note\s+(.+)", message.strip())
    if m:
        data["notes"].append(m.group(1).strip())
        save_data(data)
        return "Note saved 📝"
    if "show notes" in msg:
        return "\n".join(f"- {n}" for n in data["notes"]) or "No notes yet."
    if "joke" in msg:
        return random.choice(JOKES)
    if "motivat" in msg or "quote" in msg:
        return random.choice(QUOTES)
    if "weather" in msg:
        return "I don't have a weather API key connected yet, so I can't check live weather honestly. That's a planned upgrade."
    if "thank" in msg:
        return "You're welcome! 😊"
    if msg in ("bye", "goodbye"):
        return "Goodbye! Take care 👋"
    return ("I don't know that one yet — I'm a rule-based assistant, not a large language model. "
            "Type 'help' to see what I can do.")

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/api/chat", methods=["POST"])
def chat():
    payload = request.get_json(silent=True) or {}
    message = str(payload.get("message", "")).strip()
    if not message:
        return jsonify({"reply": "Please type a message."}), 400
    return jsonify({"reply": reply(message)})

@app.route("/api/tasks", methods=["GET"])
def tasks():
    return jsonify(load_data()["tasks"])

@app.route("/api/health")
def health():
    return jsonify({"status": "ok", "app": "SERA AI Assistant"})

if __name__ == "__main__":
    app.run(debug=True, port=int(os.environ.get("PORT", 5000)))
