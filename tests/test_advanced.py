import io, os, sys, zipfile
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
import app as sera
from sera_v3 import extract_upload

def csrf(c): return c.get("/api/csrf").get_json()["csrf"]

def test_docx_and_image_metadata():
    buf = io.BytesIO()
    xml = ('<?xml version="1.0"?><w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
           '<w:body><w:p><w:r><w:t>SERA document about Python Flask testing.</w:t></w:r></w:p></w:body></w:document>')
    with zipfile.ZipFile(buf, "w") as z: z.writestr("word/document.xml", xml)
    kind, summary, text = extract_upload("a.docx", buf.getvalue())
    assert kind == "docx" and "Python Flask" in text
    png = b"\x89PNG\r\n\x1a\n" + b"\x00\x00\x00\rIHDR" + (800).to_bytes(4, "big") + (600).to_bytes(4, "big") + b"\x00" * 20
    kind, summary, _ = extract_upload("a.png", png)
    assert kind == "image" and "800×600" in summary

def test_branch_feedback_custom_export_delete():
    c = sera.app.test_client(); h = {"X-CSRF-Token": csrf(c)}
    cid = c.post("/api/chat", json={"message": "hi", "history": []}).get_json()["conversation_id"]
    r = c.post(f"/api/conversations/{cid}/branch", json={"edited_message": "hello edited"}, headers=h)
    assert r.status_code == 200 and r.get_json()["id"] != cid
    assert c.post("/api/feedback", json={"value": 1, "text": "good"}, headers=h).status_code == 200
    assert c.post("/api/feedback", json={"value": 5}, headers=h).status_code == 400
    assert c.post("/api/custom-instructions", json={"custom_instructions": "short Tanglish"}, headers=h).status_code == 200
    assert c.get("/api/custom-instructions").get_json()["custom_instructions"] == "short Tanglish"
    exp = c.get("/api/account/export")
    assert exp.status_code == 200 and b"conversations" in exp.data
    assert c.delete("/api/account", json={}, headers=h).status_code == 200
    assert c.get("/api/conversations").get_json() == []

def test_security_headers_csrf_isolation():
    c = sera.app.test_client()
    r = c.get("/")
    assert r.headers["X-Frame-Options"] == "DENY"
    assert "Content-Security-Policy" in r.headers
    # no CSRF -> blocked
    assert c.post("/api/feedback", json={"value": 1}).status_code == 403
    # other client cannot see conversation
    cid = c.post("/api/chat", json={"message": "hi", "history": []}).get_json()["conversation_id"]
    other = sera.app.test_client()
    assert other.get(f"/api/conversations/{cid}").status_code == 404
    assert other.patch(f"/api/conversations/{cid}", json={"title": "x"},
                       headers={"X-CSRF-Token": csrf(other)}).status_code == 404
    # upload bad type rejected
    h = {"X-CSRF-Token": csrf(c)}
    r = c.post("/api/upload", data={"file": (io.BytesIO(b"MZ"), "evil.exe")},
               content_type="multipart/form-data", headers=h)
    assert r.status_code == 400
