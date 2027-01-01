import os, sys
os.environ["SERA_DISABLE_LLM"]="1"; os.environ.pop("GEMINI_API_KEY",None)
sys.path.insert(0, os.path.join(os.path.dirname(__file__),".."))
import app as A

HIST=[{"role":"user","content":"Explain Python"},{"role":"assistant","content":"Python is a programming language. It is easy to read. It is used for AI and web apps. Many companies use it daily."}]

def test_language_detect():
    assert A.detect_language("bro ela unnav cheppu")=="tanglish"
    assert A.detect_language("మీరు ఎలా ఉన్నారు")=="telugu"
    assert A.detect_language("Explain gravity please")=="english"

def test_followup_example_uses_history(monkeypatch):
    seen={}
    def fake(m,h,c=""): seen["m"]=m; seen["h"]=h; return "Example: print('hi')"
    monkeypatch.setattr(A,"llm_reply",fake)
    assert "Example" in A.reply("Give me an example",HIST)
    assert seen["h"]==HIST and "previous topic" in seen["m"]

def test_followup_shorter_fallback(monkeypatch):
    monkeypatch.setattr(A,"llm_reply",lambda *a,**k: None)
    out=A.reply("Make it shorter",HIST)
    assert out.startswith("Python is") and len(out)<220

def test_followup_no_history_clarifies():
    assert "topic" in A.reply("Give me an example",[]).lower()
    assert "topic" in A.reply("explain",[]).lower()

def test_tanglish_followup(monkeypatch):
    monkeypatch.setattr(A,"llm_reply",lambda m,h,c="": "Tanglish example bro")
    assert A.reply("example ivvu",HIST)=="Tanglish example bro"

def test_language_switch(monkeypatch):
    seen={}
    def fake(m,h,c=""): seen["m"]=m; return "Tanglish lo answer bro"
    monkeypatch.setattr(A,"llm_reply",fake)
    assert A.reply("Tanglish lo cheppu",HIST)=="Tanglish lo answer bro"
    assert "tanglish" in seen["m"]

def test_telugu_greeting_thanks():
    assert "బాగున్నాను" in A.reply("మీరు ఎలా ఉన్నారు",[])
    assert "స్వాగతం" in A.reply("ధన్యవాదాలు",[])
    assert A.reply("Thanks bro",[])=="You're welcome, bro! 😊"

def test_personality_rules():
    for phrase in ["Tanglish","Short follow-ups","corrects you","Never repeat","clarifying"]:
        assert phrase in A.SERA_PERSONALITY

def test_cache_bounded(monkeypatch):
    import time
    A._llm_cache.clear()
    for i in range(510): A._llm_cache[str(i)]=(time.time()-i,"x")
    monkeypatch.setattr(A,"gemini_reply",lambda *a,**k:"fresh")
    # SERA_DISABLE_LLM blocks only without key; temporarily clear flag
    monkeypatch.delenv("SERA_DISABLE_LLM",raising=False)
    assert A.llm_reply("unique phase6 question",[])=="fresh"
    assert len(A._llm_cache)<=400
    A._llm_cache.clear()
