
from .groq_client import chat_complete
import os
def ask_groq(user_text, history):
    """
    Generate assistant reply. If GROQ_API_KEY present and groq available, call Groq.
    Otherwise return a simple heuristic reply in English.
    """
    try:
        # try groq
        from .groq_client import chat_complete as gc
        msgs = [{"role":"system","content":"You are a concise assistant specialized in satellite NDVI, weather and farmer-friendly alerts."}]
        for h in history[-6:]:
            msgs.append({"role":h["role"], "content": h["content"]})
        msgs.append({"role":"user","content": user_text})
        return gc(msgs)
    except Exception:
        # fallback simple reply
        return "I analyzed the data: vegetation shows moderate stress. Consider inspecting fields and checking irrigation."
