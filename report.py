
from fpdf import FPDF
import os, datetime
def generate_text_report(path, language, summary_text, timestamp=None):
    if timestamp is None: timestamp = datetime.datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S UTC")
    pdf = FPDF(); pdf.add_page(); pdf.set_font("Arial", size=12)
    pdf.cell(0,10, "SatAI Report", ln=1); pdf.cell(0,8, f"Timestamp: {timestamp}", ln=1)
    pdf.multi_cell(0,8, summary_text); os.makedirs(os.path.dirname(path), exist_ok=True); pdf.output(path); return path
