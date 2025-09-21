
SatAI — Final Complete Build (Multilingual, Webcam, Voice, Groq, Risk Indicator)

How to run locally:
1. Unzip the project and open in VS Code.
2. Create a venv and activate it:
   python -m venv venv
   # Windows PowerShell:
   .\venv\Scripts\Activate.ps1
   # mac/linux:
   source venv/bin/activate
3. Install dependencies:
   python -m pip install --upgrade pip
   python -m pip install -r requirements.txt
4. (Optional) Set GROQ API key for assistant:
   # PowerShell:
   $env:GROQ_API_KEY = "your_groq_key"
5. Run:
   streamlit run app.py

Notes:
- OpenWeather is optional; the app uses simulated CSV data by default.
- Webcam snapshot uses Streamlit's camera_input; toggle webcam from sidebar to enable capture.
- If Groq is not available, the assistant returns fallback messages.
