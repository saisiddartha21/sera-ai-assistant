import io, os, sys
os.environ["SERA_DISABLE_LLM"]="1"; os.environ["SERA_DEV"]="1"
sys.path.insert(0, os.path.join(os.path.dirname(__file__),".."))
import app as sera
def csrf(c): return c.get("/api/csrf").get_json()["csrf"]
def test_auth_isolation_upload_csv():
    a=sera.app.test_client(); b=sera.app.test_client()
    import uuid; em=f"u{uuid.uuid4().hex[:8]}@test.com"
    r=a.post("/api/auth/signup",json={"name":"Test User","email":em,"password":"password123"},headers={"X-CSRF-Token":csrf(a)})
    assert r.status_code==200, r.data
    assert a.get("/api/auth/me").get_json()["user"]["email"]==em
    assert b.get("/api/auth/me").get_json()["user"] is None
    up=a.post("/api/upload",data={"file":(io.BytesIO(b"name,marks\nA,80\nB,100\n"),"marks.csv")},
              content_type="multipart/form-data",headers={"X-CSRF-Token":csrf(a)})
    assert up.status_code==200 and "mean 90" in up.get_json()["summary"]
    did=up.get_json()["id"]
    assert b.post(f"/api/documents/{did}/ask",json={"question":"marks"},headers={"X-CSRF-Token":csrf(b)}).status_code==404
    ask=a.post(f"/api/documents/{did}/ask",json={"question":"marks"},headers={"X-CSRF-Token":csrf(a)})
    assert ask.status_code==200
    bad=a.post("/api/upload",data={"file":(io.BytesIO(b"x"),"evil.exe")},content_type="multipart/form-data",headers={"X-CSRF-Token":csrf(a)})
    assert bad.status_code==400
def test_csrf_required():
    c=sera.app.test_client()
    assert c.post("/api/auth/login",json={"email":"a@b.com","password":"x"}).status_code==403
def test_stream_and_plans():
    c=sera.app.test_client()
    r=c.get("/api/chat/stream?message=hi"); assert b"data:" in r.data
    assert c.get("/api/plans").get_json()["plans"][0]["current"] is True
def test_conversation_persist():
    c=sera.app.test_client(); csrf(c)
    r=c.post("/api/chat",json={"message":"hi"}); assert r.get_json()["conversation_id"]
    assert len(c.get("/api/conversations").get_json())>=1
