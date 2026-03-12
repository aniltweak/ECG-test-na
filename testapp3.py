"""
Edit your EXISTING app.py and apply these changes:
1) Add imports (io, glob + report_generator function)
2) Add patient input fields
3) Store result in st.session_state so download works reliably
4) Replace the old PDF section with the new hospital-style PDF download

This file block shows a FULL working app.py (replace yours полностью if you want).
If you prefer "patch only", tell me and I will give only the changed lines.
"""

import streamlit as st
import matplotlib.pyplot as plt
import time
import os
import io
import glob

from ecg_processing import analyze_ecg
from report_generator import build_ecg_report_pdf

st.set_page_config(page_title="NeuroCardiac AI Twin", layout="wide")

# ---------- DARK FUTURISTIC THEME WITH CLEAR METRICS ----------
st.markdown("""
<style>

/* Background */
body {
    background-color: #0e1117;
    color: white;
}

/* Metric Box */
div[data-testid="metric-container"] {
    background-color: #1c1f26;
    border-radius: 15px;
    padding: 15px;
    box-shadow: 0px 0px 12px rgba(0,255,255,0.3);
}

/* Metric Label */
div[data-testid="metric-container"] label {
    color: #00FFFF !important;
    font-weight: bold;
}

/* Metric Value */
div[data-testid="metric-container"] div {
    color: #FFFFFF !important;
    font-size: 28px !important;
    font-weight: bold;
}

/* Buttons */
.stButton>button {
    background-color: #00FFFF;
    color: black;
    border-radius: 10px;
    font-weight: bold;
}
</style>
""", unsafe_allow_html=True)
# ---------------------------------------------------------------

st.title("🧠❤️ NeuroCardiac AI Digital Twin")
st.markdown("### Real-Time Brain–Heart Intelligence System")

# -------------------- Patient Inputs --------------------
st.subheader("🧾 Patient Details")
c1, c2, c3 = st.columns(3)
patient_name = c1.text_input("Patient Name *")
patient_age = c2.text_input("Age *", placeholder="e.g. 35")
patient_sex = c3.selectbox("Sex *", ["Male", "Female", "Other"])

c4, c5 = st.columns(2)
patient_id = c4.text_input("Patient ID *", placeholder="e.g. P0001")
sample_test_id = c5.text_input("Sample/Test ID *", placeholder="e.g. ECG-2026-001")

st.subheader("📥 ECG Input (Existing Records)")

# Auto-detect available records from .hea files (best)
available_records = sorted({os.path.splitext(f)[0] for f in glob.glob("*.hea")})
if not available_records:
    available_records = ["100", "101"]  # fallback

record_name = st.selectbox("Select ECG Record", available_records)

# Initialize session state (so download works after analyze)
if "analysis_result" not in st.session_state:
    st.session_state["analysis_result"] = None
if "analysis_record" not in st.session_state:
    st.session_state["analysis_record"] = None

# -------------------- Analyze --------------------
if st.button("Activate Digital Twin"):
    # Validate required fields
    required = {
        "Patient Name": patient_name,
        "Age": patient_age,
        "Patient ID": patient_id,
        "Sample/Test ID": sample_test_id,
    }
    missing = [k for k, v in required.items() if not str(v).strip()]
    if missing:
        st.warning("Please fill required fields: " + ", ".join(missing))
        st.stop()

    try:
        result = analyze_ecg(record_name)
    except Exception as e:
        st.error(f"ECG analysis failed for record {record_name}. Error: {e}")
        st.stop()

    # Store result so it is available for download button
    st.session_state["analysis_result"] = result
    st.session_state["analysis_record"] = record_name

    # ---------------- CARDIAC METRICS ----------------
    st.subheader("🩺 Cardiac Metrics")
    col1, col2, col3 = st.columns(3)
    col1.metric("Heart Rate (BPM)", result["Average_HR"])
    col2.metric("RMSSD", result["RMSSD"])
    col3.metric("SDNN", result["SDNN"])

    # ---------------- EEG METRICS ----------------
    st.subheader("🧠 EEG Metrics")
    col4, col5, col6 = st.columns(3)
    col4.metric("Alpha Power", result["Alpha_Power"])
    col5.metric("Beta Power", result["Beta_Power"])
    col6.metric("Stress Index", result["Stress_Index"])

    # ---------------- AI RISK ----------------
    st.subheader("🔗 AI Risk Intelligence")
    col7, col8 = st.columns(2)
    col7.metric("Coupling Index", result["Coupling_Index"])
    col8.metric("ML Status", result["Status"])
    st.progress(int(result["Risk_Score"]))

    # ---------------- ECG Preview (one lead) ----------------
    st.subheader("📈 ECG Waveform Preview (Single Lead)")
    sig = result["Signal"]
    window = min(2000, len(sig))  # ~5-10 sec depending on sampling rate
    fig, ax = plt.subplots(figsize=(10, 3))
    ax.plot(sig[:window])
    ax.set_ylim(-3, 3)
    ax.set_title(f"ECG Waveform - Record {record_name}")
    st.pyplot(fig)

    st.success("🧠 Digital Twin Fully Activated")

# -------------------- Download Hospital-Style Report --------------------
st.subheader("📄 Patient Report (Download)")

result = st.session_state.get("analysis_result")
analysis_record = st.session_state.get("analysis_record")

if result is None:
    st.info("Run 'Activate Digital Twin' first, then you can download the report.")
else:
    # Create ECG plot PNG bytes for the PDF
    sig = result["Signal"]
    window = min(2000, len(sig))
    fig2, ax2 = plt.subplots(figsize=(10, 3))
    ax2.plot(sig[:window])
    ax2.set_ylim(-3, 3)
    ax2.set_title(f"ECG Waveform - Record {analysis_record}")

    img_buf = io.BytesIO()
    fig2.savefig(img_buf, format="png", dpi=180, bbox_inches="tight")
    ecg_png_bytes = img_buf.getvalue()

    if st.button("⬇ Download ECG Report (Hospital Style)"):
        safe_name = (patient_name.strip() or "Patient").replace(" ", "_")
        pdf_file = f"{safe_name}_ECG_Report.pdf"

        build_ecg_report_pdf(
            output_path=pdf_file,
            hospital_name="AI Analyzation",
            report_title="ECG Report",
            patient_name=patient_name.strip(),
            patient_age=patient_age.strip(),
            patient_sex=patient_sex,
            patient_id=patient_id.strip(),
            sample_test_id=sample_test_id.strip(),
            record_name=analysis_record,
            result=result,
            ecg_plot_png_bytes=ecg_png_bytes,
            # you can add these later:
            hospital_address="",
            hospital_phone="",
            hospital_email="",
            logo_png_bytes=None,
        )

        with open(pdf_file, "rb") as f:
            st.download_button(
                label="⬇ Click here to download PDF",
                data=f,
                file_name=pdf_file,
                mime="application/pdf",
            )

        os.remove(pdf_file)