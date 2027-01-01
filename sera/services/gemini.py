"""Gemini service: delegates to app.py implementation (single source of truth)."""
def _app():
    import app as A; return A
def reply(message, history=None, custom=""):
    return _app().gemini_reply(message, history, custom)
def stream(message, history=None, custom=""):
    yield from _app().gemini_stream(message, history, custom)
def vision(raw, mime, question=""):
    return _app().gemini_vision(raw, mime, question)
def model():
    return _app().gemini_model()
