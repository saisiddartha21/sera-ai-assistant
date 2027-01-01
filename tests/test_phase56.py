import os, sys, uuid
os.environ["SERA_DISABLE_LLM"]="1"
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import app as sera, sera_v3

_ip=[50]
def fresh():
    _ip[0]+=1
    c=sera.app.test_client(); c.environ_base["REMOTE_ADDR"]=f"10.10.0.{_ip[0]}"; return c
def csrf(c): return c.get("/api/csrf").get_json()["csrf"]
def signup(c,name="Asha"):
    e=f"u{uuid.uuid4().hex[:10]}@example.com"
    r=c.post("/api/auth/signup",json={"name":name,"email":e,"password":"password123","confirm_password":"password123"},headers={"X-CSRF-Token":csrf(c)})
    assert r.status_code==200, r.get_json(); return e

def test_password_stored_hashed_not_plain():
    c=fresh(); e=signup(c)
    s=sera_v3.db(); u=s.query(sera_v3.User).filter_by(email=e).first()
    assert u.pw!="password123" and ("scrypt" in u.pw or "pbkdf2" in u.pw)

def test_session_cookie_flags_and_expiry():
    assert sera.app.config["SESSION_COOKIE_HTTPONLY"] is True
    assert sera.app.config["SESSION_COOKIE_SAMESITE"]=="Lax"
    assert sera.app.config["PERMANENT_SESSION_LIFETIME"].days==7
    c=fresh(); signup(c)
    assert c.get("/api/auth/me").get_json()["user"] is not None
    c.post("/api/auth/logout",headers={"X-CSRF-Token":csrf(c)})
    assert c.get("/api/auth/me").get_json()["user"] is None
    assert c.get("/api/dashboard").status_code==401

def test_wrong_and_unknown_login_same_generic_error():
    c=fresh(); e=signup(c); c.post("/api/auth/logout",headers={"X-CSRF-Token":csrf(c)})
    r1=c.post("/api/auth/login",json={"email":e,"password":"wrongpass1"},headers={"X-CSRF-Token":csrf(c)})
    r2=c.post("/api/auth/login",json={"email":"ghost@example.com","password":"wrongpass1"},headers={"X-CSRF-Token":csrf(c)})
    assert r1.status_code==r2.status_code==401
    assert r1.get_json()["error"]==r2.get_json()["error"]

def test_reset_email_sent_via_smtp_env(monkeypatch):
    sent={}
    class FakeSMTP:
        def __init__(self,host,port,timeout=None): sent["host"]=host; sent["port"]=port
        def __enter__(self): return self
        def __exit__(self,*a): pass
        def starttls(self,context=None): sent["tls"]=True
        def login(self,u,p): sent["user"]=u
        def send_message(self,m): sent["to"]=m["To"]; sent["body"]=m.get_content()
    monkeypatch.setattr(sera_v3.smtplib,"SMTP",FakeSMTP)
    monkeypatch.setenv("SMTP_HOST","smtp-relay.brevo.com"); monkeypatch.setenv("SMTP_USER","u@brevo")
    monkeypatch.setenv("SMTP_PASS","x"); monkeypatch.setenv("SMTP_FROM","sera@example.com")
    c=fresh(); e=signup(c); c.post("/api/auth/logout",headers={"X-CSRF-Token":csrf(c)})
    r=c.post("/api/auth/forgot",json={"email":e},headers={"X-CSRF-Token":csrf(c)})
    assert r.status_code==200 and sent["to"]==e and sent["tls"]
    token=[l for l in sent["body"].splitlines() if len(l)>20 and " " not in l][0]
    r=c.post("/api/auth/reset",json={"token":token,"password":"newpassword9"},headers={"X-CSRF-Token":csrf(c)})
    assert r.status_code==200
    # single-use
    r=c.post("/api/auth/reset",json={"token":token,"password":"newpassword9"},headers={"X-CSRF-Token":csrf(c)})
    assert r.status_code==400
    # ghost email: same message, no email sent
    sent.clear()
    r=c.post("/api/auth/forgot",json={"email":"ghost@example.com"},headers={"X-CSRF-Token":csrf(c)})
    assert "to" not in sent and "reset token" in r.get_json()["message"]

def test_no_smtp_configured_is_honest_no_crash(monkeypatch):
    for k in ("SMTP_HOST","SMTP_USER","SMTP_FROM"): monkeypatch.delenv(k,raising=False)
    assert sera_v3.send_reset_email("a@b.com","tok")==False

def test_auth_ui_polish_markers():
    js=open(os.path.join(os.path.dirname(__file__),"..","static","script.js")).read()
    css=open(os.path.join(os.path.dirname(__file__),"..","static","style.css")).read()
    for m in ("authtabs","tabLogin","tabSignup","aria-modal","Please wait","aResetBox","Escape"):
        assert m in js, m
    for m in (".authtabs","max-height:92dvh","body.dark .authcard","@media(max-width:480px)"):
        assert m in css, m
    assert "aLogin" not in js  # old cluttered dual-button modal gone
