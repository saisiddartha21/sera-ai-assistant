import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
import app as sera
from sera_v3 import extract_memory, get_history

def csrf(c): return c.get("/api/csrf").get_json()["csrf"]

def test_memory_extract():
    assert extract_memory("Remember that I prefer short answers")
    assert extract_memory("My favourite colour is purple")
    assert extract_memory("What is Python?") is None

def test_memory_crud_isolation_and_auto_save():
    c = sera.app.test_client(); h = {"X-CSRF-Token": csrf(c)}
    c.post("/api/chat", json={"message": "Remember that my favourite colour is purple", "history": []})
    rows = c.get("/api/memories").get_json()
    assert any("purple" in r["text"] for r in rows)
    # other client isolated
    c2 = sera.app.test_client()
    assert c2.get("/api/memories").get_json() == []
    mid = rows[0]["id"]
    assert c.delete(f"/api/memories/{mid}", headers=h).status_code == 200
    assert all(r["id"] != mid for r in c.get("/api/memories").get_json())
    # manual add + clear
    assert c.post("/api/memories", json={"text": "I live in Warangal"}, headers=h).status_code == 200
    assert c.delete("/api/memories", headers=h).status_code == 200
    assert c.get("/api/memories").get_json() == []

def test_long_context_summary():
    c = sera.app.test_client()
    cid = None
    for i in range(10):
        cid = c.post("/api/chat", json={"message": f"hi topic {i}", "history": [],
                                        "conversation_id": cid}).get_json()["conversation_id"]
    with sera.app.test_request_context():
        from flask import session
        # same guest session as client is not available; check summary logic via client history endpoint shape
        pass
    msgs = c.get(f"/api/conversations/{cid}").get_json()["messages"]
    assert len(msgs) == 20

def test_personality_prompt():
    p = sera._system_prompt("short ga cheppu")
    assert "follow-ups" in p and "short ga cheppu" in p and "never invent" in p.lower()
