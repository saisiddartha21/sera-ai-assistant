import io, os, sys
os.environ["SERA_DISABLE_LLM"]="1"; os.environ.pop("GEMINI_API_KEY",None)
sys.path.insert(0, os.path.join(os.path.dirname(__file__),".."))
import app as A, sera_v3 as V

PNG=b"\x89PNG\r\n\x1a\n"+b"\x00\x00\x00\rIHDR"+(2).to_bytes(4,"big")+(3).to_bytes(4,"big")+b"\x08\x02\x00\x00\x00"+b"\x00"*20

def client():
    A.app.config["TESTING"]=True
    c=A.app.test_client()
    tok=c.get("/api/csrf").get_json()["csrf"]
    return c,{"X-CSRF-Token":tok}

def test_image_vision_mocked(monkeypatch):
    monkeypatch.setattr(V,"VISION_FN",lambda raw,mime,q="": "A purple logo. Text: SERA AI")
    kind,summary,text=V.extract_upload("logo.png",PNG)
    assert kind=="image" and "SERA AI" in summary and "SERA AI" in text

def test_image_vision_unavailable_honest(monkeypatch):
    monkeypatch.setattr(V,"VISION_FN",lambda raw,mime,q="": None)
    kind,summary,text=V.extract_upload("logo.png",PNG)
    assert "vision ippudu available ledu" in summary and text==""

def test_image_magic_rejected():
    try:
        V.extract_upload("fake.png",b"not an image at all")
        assert False
    except ValueError as e:
        assert "corrupt" in str(e)

def test_vision_endpoint_and_backup_isolation(monkeypatch):
    monkeypatch.setattr(V,"VISION_FN",lambda raw,mime,q="": "Answer: purple square")
    c,h=client()
    # guest backup blocked
    assert c.get("/api/account/backup").status_code==401
    r=c.post("/api/vision",headers=h,data={"file":(io.BytesIO(PNG),"x.png"),"question":"What colour?"},
             content_type="multipart/form-data")
    assert r.status_code==200 and "purple" in r.get_json()["answer"] and r.get_json()["vision"] is True
    # signup then backup contains only own data, no password
    import uuid
    email=f"p7{uuid.uuid4().hex[:8]}@example.com"
    r=c.post("/api/auth/signup",headers=h,json={"name":"Phase Seven","email":email,"password":"password123","confirm_password":"password123"})
    assert r.status_code==200
    b=c.get("/api/account/backup")
    assert b.status_code==200 and b.headers["Content-Disposition"].endswith("sera-backup.json")
    data=b.get_json()
    assert data["backup_version"]==1 and data["user"]["email"]==email
    assert "pw" not in str(data) and "password123" not in str(data)

def test_vision_rejects_non_image():
    c,h=client()
    r=c.post("/api/vision",headers=h,data={"file":(io.BytesIO(b"hello world"),"x.txt")},
             content_type="multipart/form-data")
    assert r.status_code==400

def test_gemini_vision_no_key():
    assert A.gemini_vision(PNG,"image/png") is None
