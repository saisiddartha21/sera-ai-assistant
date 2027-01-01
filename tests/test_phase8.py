import os, sys
os.environ["SERA_DISABLE_LLM"]="1"; os.environ.pop("GEMINI_API_KEY",None)
sys.path.insert(0, os.path.join(os.path.dirname(__file__),".."))
import app as A

ROOT=os.path.join(os.path.dirname(__file__),"..")
def test_tree_exists():
    for rel in ["config.py","sera/services/gemini.py","sera/services/conversation.py",
                "sera/services/memory.py","sera/models/user.py","sera/utils/helpers.py",
                "templates/login.html","static/css/style.css","static/js/script.js",
                "static/images/README.md","static/assets/README.md","docs/setup.md",
                "docs/screenshots/README.md","docs/ci-manual.md"]:
        assert os.path.exists(os.path.join(ROOT,rel)), rel

def test_login_page_and_static():
    c=A.app.test_client()
    r=c.get("/login"); assert r.status_code==200 and b"SERA AI" in r.data and b"/api/auth/login" in r.data
    assert c.get("/static/css/style.css").status_code==200
    assert c.get("/static/js/script.js").status_code==200
    home=c.get("/").data.decode()
    assert "/static/css/style.css" in home and "/static/js/script.js" in home

def test_service_wrappers():
    from sera.services import gemini, memory
    from sera.models.user import User
    from sera.utils.helpers import first_name, clean_text
    assert gemini.model()
    assert memory.extract("remember my password is x") is None
    assert User.__tablename__=="users"
    assert first_name("Sai Siddartha")=="Sai" and clean_text(" a  b ")== "a b"
    import config
    assert config.MAX_CONTENT_LENGTH>0
