import pathlib
ROOT=pathlib.Path(__file__).resolve().parent.parent
def test_premium_design_system():
    css=(ROOT/"static/css/style.css").read_text()
    for t in ["--c-accent:#5146E5","--s1:8px","--s8:64px","--t-display","--t-body:16px","--t-label:12px","60-30-10","#hero3d","ripple","prefers-reduced-motion"]:
        assert t in css, t
    assert css==(ROOT/"static/style.css").read_text()
def test_premium_js_and_vendor():
    js=(ROOT/"static/js/premium.js").read_text()
    for t in ["THREE","ScrollTrigger","gsap","ripple","prefers-reduced-motion"]:
        assert t in js
    for f in ["three.min.js","gsap.min.js","ScrollTrigger.min.js"]:
        assert (ROOT/"static/js/vendor"/f).stat().st_size>10000
    html=(ROOT/"templates/index.html").read_text()
    assert "premium.js?v=4.6" in html and "vendor/three.min.js" in html
def test_version_46(client=None):
    assert "4.6" in (ROOT/"sera/routes/core.py").read_text()
