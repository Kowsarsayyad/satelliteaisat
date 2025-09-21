import streamlit as st, os, time, datetime, requests, json
import pandas as pd, numpy as np
from src.utils import read_image_bytes, to_pil_bgr
from src.geospatial import compute_ndvi_rgb, colorize
from src.simulator import CSVSimulator
from src.forecast import quick_forecast
from src.report import generate_text_report
from src.voice import speak_save
from src.i18n import t
from src.risk import calculate_risk
from src.assistant import ask_groq
from src.groq_client import chat_complete as groq_chat  # Groq AI

# -------------------- Page Config --------------------
st.set_page_config(
    page_title="🛰️ SATELLITE-AI FOR DISASTER & AGRICULTURE MONITORING",
    layout="wide",
    page_icon="🛰️"
)

# -------------------- Languages --------------------
langs = ["en","hi","te","ta","bn","kn","ml","mr","gu","ur"]
if "lang" not in st.session_state: st.session_state.lang = "en"

# Language selector
st.sidebar.markdown("### 🌐 " + t("language", st.session_state.lang))
sel = st.sidebar.selectbox(
    "", langs,
    index=langs.index(st.session_state.lang),
    key="lang_select"
)
st.session_state.lang = sel
lang = st.session_state.lang
t_ = lambda key: t(key, lang)

# -------------------- Sidebar --------------------
enable_webcam = st.sidebar.checkbox("📷 " + t_("enable_webcam"), value=False)
mode_options = [
    t_("live_monitor")+" 📈",
    t_("analyze_image")+" 🖼️",
    t_("before_after")+" 🔄",
    t_("forecast")+" ⛅",
    t_("assistant")+" 💬",
    t_("reports")+" 📄"
]
mode = st.sidebar.radio("🛠️ " + t_("mode"), mode_options)
interval = st.sidebar.slider("⏱️ " + t_("sim_interval"), 1, 10, 3)
city = st.sidebar.text_input("🏙️ " + t_("select_city"), value="New Delhi")
openweather_key = st.sidebar.text_input("🔑 " + t_("openweather_key"), type="password")

# -------------------- Set Background per Mode --------------------
backgrounds = {
    t_("live_monitor")+" 📈": "assets/bg_live_monitor.jpg",
    t_("analyze_image")+" 🖼️": "assets/bg_analyze_image.jpg",
    t_("before_after")+" 🔄": "assets/bg_before_after.jpg",
    t_("forecast")+" ⛅": "assets/bg_forecast.jpg",
    t_("assistant")+" 💬": "assets/bg_assistant.jpg",
    t_("reports")+" 📄": "assets/bg_reports.jpg"
}
bg_file = backgrounds.get(mode, None)
if bg_file and os.path.exists(bg_file):
    st.markdown(
        f"""
        <style>
        .stApp {{
            background-image: url('{bg_file}');
            background-size: cover;
            background-position: center;
            background-attachment: fixed;
        }}
        </style>
        """,
        unsafe_allow_html=True
    )

# -------------------- Header --------------------
col1, col2 = st.columns([1,6])
with col1:
    fp = os.path.join("assets","flags", f"{lang}.png")
    if os.path.exists(fp): st.image(fp, width=64)
with col2:
    st.title("🛰️ SATELLITE-AI FOR DISASTER & AGRICULTURE MONITORING")

st.markdown("---")

# -------------------- Simulator --------------------
sim = CSVSimulator("assets/simulated_data.csv", interval=max(1,int(interval)))
if "sim_started" not in st.session_state:
    sim.start()
    st.session_state.sim_started = True

def fetch_weather(key, city):
    if not key: return None
    try:
        r = requests.get(f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid={key}&units=metric", timeout=10)
        d = r.json()
        return {
            "temp": d["main"]["temp"],
            "humidity": d["main"]["humidity"],
            "condition": d["weather"][0]["description"],
            "rain": d.get("rain",{}).get("1h",0)
        }
    except: return None

# -------------------- Mode: Live Monitor --------------------
if mode.startswith(t_("live_monitor")):
    st.header("📈 " + t_("live_monitor"))
    data = sim.current()
    if data is None or data.empty:
        st.info("⏳ " + t_("waiting_for_data"))
    else:
        latest = data.iloc[-1]
        ndvi = float(latest["ndvi"]); temp=float(latest["temperature"]); rain=float(latest["rainfall"])
        weather = fetch_weather(openweather_key, city) or {"temp": temp, "humidity":50, "condition":"simulated", "rain": rain}
        level, expl = calculate_risk(ndvi=ndvi, temperature=weather["temp"], rainfall=weather["rain"], weather_condition=weather["condition"])

        colA, colB = st.columns([2,1])
        with colA:
            st.subheader("🌱 " + t_("mean_ndvi"))
            st.metric(t_("mean_ndvi"), f"{ndvi:.2f}")
            st.metric(t_("forecast"), f"{weather['temp']:.1f} °C")
            st.line_chart(data.set_index("timestamp")["ndvi"])
        with colB:
            color = "#2ecc71" if level=="Safe" else "#f1c40f" if level=="Caution" else "#e74c3c"
            level_key = "status_safe" if level=="Safe" else "status_caution" if level=="Caution" else "status_critical"
            st.markdown(
                f"<div style='background:{color}; padding:16px; border-radius:12px'>"
                f"<h3 style='color:white'>⚠️ {t_('risk_level')}: {t_(level_key)}</h3>"
                f"<p style='color:white'>{expl}</p></div>", unsafe_allow_html=True
            )
            if st.button('🔊 ' + t_("speak_risk")):
                lg = lang if lang in ['en','hi','te','ta','kn','ml','gu','mr','bn','ur'] else 'en'
                mp3 = speak_save(f"{t_('risk_level')}: {t_(level_key)}. {expl}", lang=lg)
                if mp3: st.audio(mp3, format='audio/mp3')

# -------------------- Mode: Analyze Image --------------------
elif mode.startswith(t_("analyze_image")):
    st.header("🖼️ " + t_("analyze_image"))
    snapshot_file = None
    if enable_webcam:
        img_file = st.camera_input("")
        if img_file:
            snapshot_file = img_file
            st.image(img_file)
            if st.button(t_("capture_snapshot")):
                bytes_data = img_file.read()
                os.makedirs("assets", exist_ok=True)
                with open("assets/captured.png","wb") as f: f.write(bytes_data)
                st.success("✅ " + t_("snapshot_saved"))

    uploaded = st.file_uploader(t_("upload_image"), type=['png','jpg','tif'])
    file = uploaded if uploaded else snapshot_file
    if file:
        img_bytes = file.read()
        arr = read_image_bytes(img_bytes)
        ndvi = compute_ndvi_rgb(arr)
        vis = colorize(ndvi)
        st.image(to_pil_bgr(arr), caption=t_("upload_image"))
        st.image(vis, caption=t_("mean_ndvi"))
        st.metric(t_("mean_ndvi"), f"{ndvi.mean():.2f}")

        # NDVI summary
        if ndvi.mean()<0.2: summary_en="Vegetation severely stressed. Immediate action recommended."
        elif ndvi.mean()<0.4: summary_en="Moderate vegetation stress detected. Check irrigation."
        else: summary_en="Vegetation looks healthy."
        st.markdown("**English:** " + summary_en)

        # Translate using Groq AI
        try:
            prompt = f"Translate this to {lang}: {summary_en}"
            translated = groq_chat([{"role":"user","content":prompt}])
        except:
            translated = summary_en
        st.markdown(f"**{lang}:** {translated}")
        if st.button(t_("analyze_snapshot")):
            mp3 = speak_save(translated, lang=lang)
            if mp3: st.audio(mp3, format='audio/mp3')

# -------------------- Mode: Before/After --------------------
elif mode.startswith(t_("before_after")):
    st.header("🔄 " + t_("before_after"))
    b = st.file_uploader("📷 " + t_("upload_before_image"), key="before", type=['png','jpg','tif'])
    a = st.file_uploader("📷 " + t_("upload_after_image"), key="after", type=['png','jpg','tif'])
    if b and a:
        b_arr = read_image_bytes(b.read()); a_arr = read_image_bytes(a.read())
        ndvi_b = compute_ndvi_rgb(b_arr); ndvi_a = compute_ndvi_rgb(a_arr)
        st.image(colorize(ndvi_b), caption="🟢 " + t_("before_ndvi"))
        st.image(colorize(ndvi_a), caption="🟢 " + t_("after_ndvi"))
        st.metric(t_("mean_ndvi")+" Before", f"{ndvi_b.mean():.2f}")
        st.metric(t_("mean_ndvi")+" After", f"{ndvi_a.mean():.2f}")
        if st.button(t_("generate_report")):
            summary = f"Mean NDVI Before: {ndvi_b.mean():.2f}\nMean NDVI After: {ndvi_a.mean():.2f}"
            fname = f"reports/report_{int(time.time())}.pdf"
            generate_text_report(fname, lang, summary)
            st.success("✅ " + t_("report_saved"))
            st.download_button(t_("download_report"), open(fname,'rb').read(), file_name=os.path.basename(fname), mime='application/pdf')

# -------------------- Mode: Forecast --------------------
elif mode.startswith(t_("forecast")):
    st.header("⛅ " + t_("forecast"))
    uploaded = st.file_uploader("📄 " + t_("upload_csv"), type=['csv'])
    if uploaded:
        df = pd.read_csv(uploaded, parse_dates=['timestamp'])
        fc = quick_forecast(df, horizon=7)
        st.dataframe(fc)
        st.line_chart(pd.concat([df.set_index('timestamp')['ndvi'], fc.set_index('timestamp')['forecast']], axis=1))

# -------------------- Mode: Assistant --------------------
elif mode.startswith(t_("assistant")):
    st.header("💬 " + t_("assistant"))
    if 'assistant_history' not in st.session_state: st.session_state.assistant_history = []
    user_input = st.text_area("🗣️ " + t_("ask_assistant"), height=120)
    cols = st.columns([1,1,1])
    with cols[0]:
        if st.button("📨 " + t_("send")) and user_input.strip():
            st.session_state.assistant_history.append({"role":"user","content":user_input})
            try:
                reply = ask_groq(user_input, st.session_state.assistant_history)
            except:
                reply = t_("assistant_offline")
            st.session_state.assistant_history.append({"role":"assistant","content":reply})
            os.makedirs("logs", exist_ok=True)
            ts=int(time.time())
            with open(f"logs/assistant_{ts}.txt","w",encoding="utf-8") as f:
                for m in st.session_state.assistant_history: f.write(f"{m['role'].upper()}: {m['content']}\n\n")
            st.success("✅ " + t_("assistant_replied"))

    with cols[1]:
        if st.button("🔊 " + t_("speak_last_reply")):
            last=""
            for msg in reversed(st.session_state.assistant_history):
                if msg["role"]=="assistant": last=msg["content"]; break
            if last:
                mp3 = speak_save(last, lang=lang)
                if mp3: st.audio(mp3, format='audio/mp3')
                else: st.error("❌ " + t_("tts_failed"))
            else: st.info("ℹ️ " + t_("no_reply_available"))

    with cols[2]:
        if st.button("🗑️ " + t_("clear_history")):
            st.session_state.assistant_history=[]
            st.success("✅ " + t_("history_cleared"))

    st.markdown("### " + t_("conversation"))
    for msg in st.session_state.assistant_history:
        role=msg["role"]
        if role=="user": st.markdown(f"**👤 You:** {msg['content']}")
        else: st.markdown(f"**🤖 Assistant:** {msg['content']}")

# -------------------- Mode: Reports --------------------
elif mode.startswith(t_("reports")):
    st.header("📄 " + t_("reports"))
    if os.path.exists("logs/realtime_log.csv"):
        st.download_button(t_("download_logs"), open("logs/realtime_log.csv","rb").read(), file_name='realtime_log.csv')
    reports = sorted([f for f in os.listdir("reports") if f.endswith('.pdf')], reverse=True) if os.path.exists("reports") else []
    st.write("📂 " + t_("recent_reports"))
    for r in reports:
        st.write(r)
        st.download_button("⬇️ " + r, open(os.path.join('reports',r),'rb').read(), file_name=r, mime='application/pdf')

# -------------------- Footer --------------------
st.markdown('---')
st.markdown('<div style="text-align:center; color:#666;">Team SatAI — SIH 2025 🛰️</div>', unsafe_allow_html=True)
