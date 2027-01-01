import io, zipfile
import pytest
from sera_v3 import extract_upload, data_answer, chart_svg

def csrf(c): return c.get("/api/csrf").get_json()["csrf"]
def up(c,data,name):
    return c.post("/api/upload",data={"file":(io.BytesIO(data),name)},content_type="multipart/form-data",headers={"X-CSRF-Token":csrf(c)})

def test_validation():
    for name,raw in [("a.csv",b""),("a.pdf",b"not pdf"),("a.docx",b"nope"),("a.xlsx",b"nope"),("a.csv",b"\x00\x01")]:
        with pytest.raises(Exception): extract_upload(name,raw)

def test_stats_chart():
    kind,summary,text=extract_upload("m.csv",b"name,marks\nA,80\nB,100\n")
    assert "total 180" in summary and "average = 90" in data_answer(text,"average marks")
    assert "total = 180" in data_answer(text,"total marks")
    assert "<svg" in chart_svg(text,"m.csv")

def test_docx_xlsx():
    buf=io.BytesIO()
    with zipfile.ZipFile(buf,"w") as z:
        z.writestr("word/document.xml",'<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:body><w:p><w:r><w:t>SERA revenue is 5000 rupees.</w:t></w:r></w:p></w:body></w:document>')
    kind,summary,text=extract_upload("a.docx",buf.getvalue()); assert "5000" in text
    import pandas as pd
    buf=io.BytesIO(); pd.DataFrame({"x":[1,2]}).to_excel(buf,index=False)
    kind,summary,text=extract_upload("a.xlsx",buf.getvalue()); assert kind=="excel"

def test_files_owner_isolation_and_ask():
    from app import app
    app.config["TESTING"]=True; a=app.test_client(); b=app.test_client()
    r=up(a,b"name,marks\nA,80\nB,100\n","marks.csv"); assert r.status_code==200, r.data
    fid=r.get_json()["id"]
    assert a.get("/api/files").get_json()
    assert b.get(f"/api/files/{fid}/download").status_code==404
    assert b.delete(f"/api/files/{fid}",headers={"X-CSRF-Token":csrf(b)}).status_code==404
    ans=a.post(f"/api/documents/{fid}/ask",json={"question":"total marks"},headers={"X-CSRF-Token":csrf(a)})
    assert "180" in ans.get_json()["answer"]
    assert a.get(f"/api/files/{fid}/chart.svg").status_code==200
    assert b"marks" in a.get(f"/api/files/{fid}/download").data
    assert a.delete(f"/api/files/{fid}",headers={"X-CSRF-Token":csrf(a)}).status_code==200
    # corrupted + large rejected
    assert up(a,b"junk","x.pdf").status_code==400
    assert up(a,b"x"*(5*1024*1024+1),"big.txt").status_code in (400,413)
