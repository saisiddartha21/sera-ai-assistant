from sera_v3 import extract_memory, is_sensitive
def test_sensitive_not_saved():
    for m in ["remember my password is abc123","remember my OTP is 123456","my api key is xyz","remember my bank account number 123","remember my phone number 999"]:
        assert extract_memory(m) is None, m
def test_transient_not_saved():
    for m in ["I am confused","I am happy today","I am tired","I am busy now"]:
        assert extract_memory(m) is None, m
def test_real_memory_saved():
    assert extract_memory("remember my favourite colour is purple")
    assert extract_memory("I prefer Tanglish replies")
def test_question_not_saved():
    assert extract_memory("remember what is my name?") is None
