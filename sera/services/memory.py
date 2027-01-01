"""Memory service: long-term user memory from sera_v3 (sensitive-filtered)."""
def extract(message):
    from sera_v3 import extract_memory; return extract_memory(message)
def save(owner, text):
    from sera_v3 import save_memory; return save_memory(owner, text)
def list_for(owner, query="", limit=20):
    from sera_v3 import memories_for; return memories_for(owner, query, limit)
