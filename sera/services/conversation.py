"""Conversation service: history/context from sera_v3 (owner-isolated)."""
def history(conv_id, limit=12):
    from sera_v3 import get_history; return get_history(conv_id, limit)
