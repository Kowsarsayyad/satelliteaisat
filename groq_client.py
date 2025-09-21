
import os
try:
    from groq import Groq
except Exception:
    Groq = None

def get_client():
    key = os.getenv("GROQ_API_KEY")
    if not key:
        return None
    if Groq is None:
        return None
    return Groq(api_key=key)

def chat_complete(messages, model=None, temperature=0.2, max_tokens=512):
    client = get_client()
    if client is None:
        raise RuntimeError("Groq client or API key not available")
    model = model or os.getenv("GROQ_MODEL_CHAT", "llama-3.1-70b-versatile")
    resp = client.chat.completions.create(model=model, messages=messages, temperature=temperature, max_tokens=max_tokens)
    try:
        return resp.choices[0].message.content.strip()
    except Exception:
        return str(resp)
