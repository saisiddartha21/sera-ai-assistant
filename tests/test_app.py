import os, sys
os.environ["SERA_DISABLE_LLM"]="1"
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import app as sera
client = sera.app.test_client()
def chat(m): return client.post("/api/chat", json={"message": m}).get_json()["reply"]
def test_health(): assert client.get("/api/health").get_json()["status"]=="ok"
def test_home(): assert b"SERA AI" in client.get("/").data
def test_hi(): assert chat("hi")=="Hi! How can I help you today?"
def test_who(): assert chat("who are you")=="I'm SERA AI, your personal AI assistant, developed by Saisiddartha."
def test_code(): assert "fibonacci" in chat("python code for fibonacci").lower()
def test_calc(): assert "110" in chat("calculate 25*4+10")
def test_gk(): assert "New Delhi" in chat("capital of india")
def test_fallback(): assert "help" in chat("explain quantum physics xyz").lower()
def test_tasks(tmp_path,monkeypatch):
    monkeypatch.setattr(sera,"DATA_FILE",str(tmp_path/"d.json"))
    assert "added" in chat("add task study Python").lower()
    assert "study Python" in chat("show tasks")
def test_security_headers():
    r=client.get("/"); assert r.headers.get("X-Content-Type-Options")=="nosniff"
def test_calc_dos_guard():
    assert "110" not in chat("calculate 9**9**9")
def test_long_message_capped():
    assert client.post("/api/chat",json={"message":"hi "*2000}).status_code in (200,429)
def test_image_honest():
    assert "prompt" in chat("generate image of a cat").lower()
def test_data_analyzer():
    assert "mean 25" in chat("analyze 10 20 30 40")
def test_image_gen():
    r=chat("generate image of purple robot"); assert "image.pollinations.ai" in r
def test_summarize():
    assert "Summary" in chat("summarize: "+"Python is great. It is used for AI. Many people learn it daily. Flask builds web apps. "*2)
def test_csv():
    assert "CSV analysis" in chat("analyze csv\n10,20\n30,40")
def test_usage():
    assert client.get("/api/usage").get_json()["plan"]=="free"
