import pathlib, sys
ROOT=pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0,str(ROOT))
def test_mobile_shell_css():
    css=(ROOT/"static/css/style.css").read_text()
    for t in ["--vvh","100dvh","visualViewport" if False else "kb-open","quickchips","safe-area-inset-bottom","#chatView{display:flex;flex-direction:column;flex:1;min-height:0","overscroll-behavior"]:
        assert t in css, t
    assert css==(ROOT/"static/style.css").read_text()
def test_keyboard_js_and_chips():
    js=(ROOT/"static/js/script.js").read_text()
    for t in ["visualViewport","--vvh","--vvt","kb-open","offsetTop"]:
        assert t in js, t
    html=(ROOT/"templates/index.html").read_text()
    assert "quickchips" in html and "interactive-widget=resizes-content" in html and "viewport-fit=cover" in html
    assert "?v=4.7" in html
def test_image_generation_intent():
    import app
    for q in ["Generate an image of a cat","create an image of a robot","make a poster of Hyderabad","image of mountains"]:
        r=app.reply(q); assert "image.pollinations.ai" in r and "cannot" not in r.lower(), q
    assert "image.pollinations.ai" in "".join(app.stream_reply("create an image of a purple robot"))
def test_no_invented_name():
    import app
    assert app.reply("hi")=="Hi! How can I help you today?"
    assert "never invent or guess" in app.SERA_PERSONALITY
    assert "CAN generate images" in app.SERA_PERSONALITY
def test_version_47():
    assert '"version": "4.7"' in (ROOT/"sera/routes/core.py").read_text()
