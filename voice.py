
from gtts import gTTS
import tempfile, os, shutil, time
def speak_save(text, lang='en'):
    try:
        tts = gTTS(text=text, lang=lang)
        tmp = tempfile.NamedTemporaryFile(delete=False, suffix='.mp3')
        tmp.close()
        tts.save(tmp.name)
        os.makedirs('voice_logs', exist_ok=True)
        dst = os.path.join('voice_logs', f'voice_{int(time.time())}.mp3')
        shutil.copy(tmp.name, dst)
        return dst
    except Exception as e:
        return None
