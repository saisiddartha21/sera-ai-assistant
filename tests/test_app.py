import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import app as sera

client = sera.app.test_client()

def chat(msg):
    return client.post("/api/chat", json={"message": msg}).get_json()["reply"]

def test_health():
    assert client.get("/api/health").get_json()["status"] == "ok"

def test_home():
    assert b"SERA AI Assistant" in client.get("/").data

def test_greeting_and_help():
    assert "SERA" in chat("hello")
    assert "calculate" in chat("help")

def test_calculator():
    assert "110" in chat("calculate 25*4+10")

def test_task_flow(tmp_path, monkeypatch):
    monkeypatch.setattr(sera, "DATA_FILE", str(tmp_path / "data.json"))
    assert "Task added" in chat("add task study Python")
    assert "study Python" in chat("show tasks")
    assert "done" in chat("done 1").lower()

def test_honest_fallback():
    assert "rule-based" in chat("explain quantum physics in detail")
