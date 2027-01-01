import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
os.environ["SERA_DISABLE_LLM"] = ""
import app as sera

class FakeChunk:
    def __init__(self, text): self.text = text
class FakeModels:
    def generate_content(self, model, contents, config):
        assert model  # model chain tries current flash models before env fallback
        assert contents[-1]["parts"][0]["text"] == "explain that again"
        assert contents[0]["role"] == "user" and contents[1]["role"] == "model"
        return FakeChunk("Gemini answer with context")
    def generate_content_stream(self, model, contents, config):
        yield FakeChunk("Hello ")
        yield FakeChunk("Siddhu")
class FakeClient:
    models = FakeModels()

def test_gemini_primary_with_context(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "test-key-not-real")
    monkeypatch.setenv("GEMINI_MODEL", "gemini-test")
    monkeypatch.setattr(sera, "_gemini_client", lambda: FakeClient())
    sera._llm_cache.clear()
    hist = [{"role": "user", "content": "what is gravity"},
            {"role": "assistant", "content": "Gravity pulls objects"}]
    assert sera.llm_reply("explain that again", hist) == "Gemini answer with context"

def test_gemini_stream_tokens(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "test-key-not-real")
    monkeypatch.setattr(sera, "_gemini_client", lambda: FakeClient())
    assert "".join(sera.gemini_stream("hi there friend", [])) == "Hello Siddhu"
    assert "".join(sera.stream_reply("explain quantum computing please", [])) == "Hello Siddhu"

def test_gemini_quota_friendly(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "test-key-not-real")
    def boom(): raise RuntimeError("429 RESOURCE_EXHAUSTED")
    # client creation succeeds, generate raises
    class Bad:
        class models:
            @staticmethod
            def generate_content(**kw): raise RuntimeError("429 RESOURCE_EXHAUSTED")
    monkeypatch.setattr(sera, "_gemini_client", lambda: Bad())
    monkeypatch.setattr(sera, "llm_reply", lambda m, h=None: None)
    # reply() calls module llm_reply; quota flag set by gemini_reply directly
    assert sera.gemini_reply("anything", []) is None
    assert sera._last_gemini_error == "quota"

def test_no_key_fallback_health(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    c = sera.app.test_client()
    d = c.get("/api/health").get_json()
    assert d["gemini"] is False and d["version"] in ("3.1","3.7","3.9","4.1","4.2","4.3","4.4","4.5","4.6","4.7")

def test_rename_search_delete_conversation():
    c = sera.app.test_client()
    csrf = c.get("/api/csrf").get_json()["csrf"]
    r = c.post("/api/chat", json={"message": "hi zqxunique", "history": []}, headers={"X-Forwarded-For":"10.8.0.1"})
    cid = r.get_json()["conversation_id"]
    assert cid
    h = {"X-CSRF-Token": csrf}
    assert c.patch(f"/api/conversations/{cid}", json={"title": "Gemini chat"}, headers=h).status_code == 200
    rows = c.get("/api/conversations?q=Gemini").get_json()
    assert any(x["id"] == cid and x["title"] == "Gemini chat" for x in rows)
    # search by message content
    rows2 = c.get("/api/conversations?q=zqxunique").get_json()
    assert any(x["id"] == cid for x in rows2)
    assert c.delete(f"/api/conversations/{cid}", headers=h).status_code == 200
    assert c.get(f"/api/conversations/{cid}").status_code == 404
