import os, sys, uuid
os.environ["SERA_DISABLE_LLM"]="1"
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import app as sera

_ip=[10]
def fresh():
    _ip[0]+=1
    c=sera.app.test_client(); c.environ_base["REMOTE_ADDR"]=f"10.9.0.{_ip[0]}"; c._ip=f"10.9.0.{_ip[0]}"; return c
def chat(c,m): return c.post("/api/chat",json={"message":m},headers={"X-Forwarded-For":getattr(c,"_ip","10.9.9.9")}).get_json()["reply"]
def csrf(c): return c.get("/api/csrf").get_json()["csrf"]
def signup(c,name):
    e=f"u{uuid.uuid4().hex[:10]}@example.com"
    r=c.post("/api/auth/signup",json={"name":name,"email":e,"password":"password123"},
             headers={"X-CSRF-Token":csrf(c)})
    assert r.status_code==200, r.get_json()
    return e

def test_guest_neutral_greeting_and_identity():
    c=fresh()
    assert c.get("/api/auth/me").get_json()["user"] is None
    assert chat(c,"hi")=="Hi! How can I help you today?"
    assert chat(c,"What is your name?")=="I'm SERA AI, your personal AI assistant, developed by Saisiddartha."
    assert "Siddartha" not in chat(c,"Who are you?")
    assert chat(c,"Who created you?")=="SERA AI was created by its developer, Marripelli Saisiddartha."
    assert len(chat(c,"What can you do?"))<260

def test_home_has_no_hardcoded_name():
    html=fresh().get("/").data.decode()
    assert "Hi! How can I help you today?" in html
    assert "Sai Siddartha" not in html and "Hello," not in html
    js=open(os.path.join(os.path.dirname(__file__),"..","static","script.js")).read()
    assert "Hi Siddhu" not in js and "applyAuth" in js and "clearPersonalLocal" in js

def test_login_greeting_uses_account_name_then_logout_neutral():
    c=fresh(); signup(c,"Priya Sharma")
    assert c.get("/api/auth/me").get_json()["user"]["name"]=="Priya Sharma"
    assert chat(c,"hi")=="Hi Priya! How can I help you today?"
    r=c.post("/api/auth/logout",headers={"X-CSRF-Token":csrf(c)})
    assert r.status_code==200
    assert c.get("/api/auth/me").get_json()["user"] is None
    assert chat(c,"hi")=="Hi! How can I help you today?"

def test_switch_accounts_no_name_leak():
    c=fresh(); signup(c,"Priya Sharma")
    assert chat(c,"hi").startswith("Hi Priya!")
    c.post("/api/auth/logout",headers={"X-CSRF-Token":csrf(c)})
    signup(c,"Arjun Kumar")
    assert chat(c,"hi")=="Hi Arjun! How can I help you today?"

def test_memory_cannot_override_authenticated_name():
    c=fresh(); signup(c,"Priya Sharma")
    # memory claiming a different name must not change greeting identity
    c.post("/api/memories",json={"text":"my name is Siddharth"},
           headers={"X-CSRF-Token":csrf(c)})
    assert chat(c,"hi")=="Hi Priya! How can I help you today?"
    assert "must never override authenticated identity" in sera.SERA_PERSONALITY
    assert "Never mention the creator" in sera.SERA_PERSONALITY

def test_followup_and_restore_conversation():
    c=fresh()
    r=c.post("/api/chat",json={"message":"calculate 2+3"},headers={"X-Forwarded-For":c._ip}).get_json()
    cid=r["conversation_id"]; assert cid
    d=c.get(f"/api/conversations/{cid}").get_json()
    assert [m["role"] for m in d["messages"]]==["user","assistant"]
    assert chat(c,"how are you")=="I'm doing well, thanks! How can I help you today?"

def test_short_followups_natural(monkeypatch):
    assert sera.reply("Okay")=="Okay 👍"
    assert "more" in sera.reply("Why?")
    assert sera.reply("Continue")=="Sure — continue what topic?"
    monkeypatch.setattr(sera,"llm_reply",lambda m,h,c="":f"Because of context: {h[-1]['content']}")
    hist=[{"role":"user","content":"Sky blue enduku?"},{"role":"assistant","content":"Light scattering valla."}]
    assert "Light scattering" in sera.reply("Why?",hist)
    assert "Light scattering" in sera.reply("Continue",hist)

def test_auth_validation_duplicate_confirm():
    c=fresh(); e=signup(c,"Priya Sharma")
    # duplicate email
    r=c.post("/api/auth/signup",json={"name":"Other","email":e,"password":"password123","confirm_password":"password123"},headers={"X-CSRF-Token":csrf(c)})
    assert r.status_code==409
    c2=fresh()
    r=c2.post("/api/auth/signup",json={"name":"X Y","email":"bad","password":"short"},headers={"X-CSRF-Token":csrf(c2)})
    assert r.status_code==400
    r=c2.post("/api/auth/signup",json={"name":"X Y","email":f"u{uuid.uuid4().hex[:8]}@example.com","password":"password123","confirm_password":"different123"},headers={"X-CSRF-Token":csrf(c2)})
    assert r.status_code==400 and "match" in r.get_json()["error"]
    r=c2.post("/api/auth/login",json={"email":"","password":""},headers={"X-CSRF-Token":csrf(c2)})
    assert r.status_code==400
    r=c2.post("/api/auth/login",json={"email":"nobody@example.com","password":"password123"},headers={"X-CSRF-Token":csrf(c2)})
    assert r.status_code==401  # generic, no enumeration

def test_forgot_no_enumeration_and_reset_single_use(monkeypatch):
    monkeypatch.setenv("SERA_DEV","1")
    c=fresh(); e=signup(c,"Priya Sharma")
    c.post("/api/auth/logout",headers={"X-CSRF-Token":csrf(c)})
    r1=c.post("/api/auth/forgot",json={"email":e},headers={"X-CSRF-Token":csrf(c)}).get_json()
    assert r1.get("dev_token")
    tok=r1["dev_token"]
    assert c.post("/api/auth/reset",json={"token":tok,"password":"newpassword123"},headers={"X-CSRF-Token":csrf(c)}).status_code==200
    assert c.post("/api/auth/reset",json={"token":tok,"password":"another12345"},headers={"X-CSRF-Token":csrf(c)}).status_code==400  # single-use
    assert c.post("/api/auth/login",json={"email":e,"password":"newpassword123"},headers={"X-CSRF-Token":csrf(c)}).status_code==200
    monkeypatch.delenv("SERA_DEV")
    a=c.post("/api/auth/forgot",json={"email":e},headers={"X-CSRF-Token":csrf(c)}).get_json()
    b=c.post("/api/auth/forgot",json={"email":"ghost@example.com"},headers={"X-CSRF-Token":csrf(c)}).get_json()
    assert a==b and "dev_token" not in a  # no enumeration

def test_dashboard_and_isolation_and_session_expiry():
    from datetime import timedelta
    assert sera.app.config["PERMANENT_SESSION_LIFETIME"]==timedelta(days=7)
    c=fresh(); assert c.get("/api/dashboard").status_code==401
    signup(c,"Priya Sharma"); chat(c,"calculate 1+1")
    d=c.get("/api/dashboard").get_json()
    assert d["user"]["name"]=="Priya Sharma" and d["counts"]["conversations"]>=1
    c2=fresh(); signup(c2,"Arjun Kumar")
    d2=c2.get("/api/dashboard").get_json()
    assert d2["user"]["name"]=="Arjun Kumar" and d2["counts"]["conversations"]==0
    # other user's conversation not accessible
    rows=c.get("/api/conversations").get_json()
    if rows: assert c2.get(f"/api/conversations/{rows[0]['id']}").status_code==404
