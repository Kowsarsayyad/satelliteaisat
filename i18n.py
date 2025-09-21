
import json, os
def load_translations():
    p = os.path.join(os.path.dirname(os.path.dirname(__file__)), "translations.json")
    try:
        with open(p, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}

_trans = load_translations()

def t(key, lang="en"):
    if not lang: lang="en"
    return _trans.get(lang, _trans.get("en", {})).get(key, key)
