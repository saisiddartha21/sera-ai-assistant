import sera_v3
def test_ssrf_blocks_private():
    assert not sera_v3._ssrf_safe("http://127.0.0.1/admin")
    assert not sera_v3._ssrf_safe("http://localhost/x")
    assert not sera_v3._ssrf_safe("file:///etc/passwd")
def test_research_citations(monkeypatch):
    monkeypatch.setattr(sera_v3,"search_sources",lambda t:[{"title":"Example News","url":"https://example.com/a","snippet":"Fact X happened","date":"Fri, 01 Jan 2027"}])
    monkeypatch.setattr(sera_v3,"extract_page",lambda u:"Fact X happened today.")
    out=sera_v3.research("topic",llm=lambda m,h,c:"Fact X happened [1].")
    assert "[1]" in out and "https://example.com/a" in out and "example.com" in out and "01 Jan 2027" in out
def test_research_no_sources(monkeypatch):
    monkeypatch.setattr(sera_v3,"search_sources",lambda t:[])
    assert sera_v3.research("x") is None
def test_research_fallback_extractive(monkeypatch):
    monkeypatch.setattr(sera_v3,"search_sources",lambda t:[{"title":"T","url":"https://example.com","snippet":"Snippet fact","date":""}])
    monkeypatch.setattr(sera_v3,"extract_page",lambda u:"")
    out=sera_v3.research("x",llm=lambda m,h,c:None)
    assert "Snippet fact [1]" in out
