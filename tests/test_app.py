import os, sys
os.environ["SERA_DISABLE_LLM"]="1"
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import app as sera
client = sera.app.test_client()
def chat(m): return client.post("/api/chat", json={"message": m}).get_json()["reply"]
def test_health(): assert client.get("/api/health").get_json()["status"]=="ok"
def test_home(): assert b"SERA AI" in client.get("/").data
def test_hi(): assert "SERA" in chat("hi")
def test_who(): assert "Siddartha" in chat("who are you")
def test_code(): assert "fibonacci" in chat("python code for fibonacci").lower()
def test_calc(): assert "110" in chat("calculate 25*4+10")
def test_gk(): assert "New Delhi" in chat("capital of india")
def test_fallback(): assert "help" in chat("explain quantum physics xyz").lower()
def test_tasks(tmp_path,monkeypatch):
    monkeypatch.setattr(sera,"DATA_FILE",str(tmp_path/"d.json"))
    assert "added" in chat("add task study Python").lower()
    assert "study Python" in chat("show tasks")
