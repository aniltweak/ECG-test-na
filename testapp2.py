import streamlit as st
import matplotlib.pyplot as plt
import time
from ecg_processing import analyze_ecg

from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, Image
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.lib.pagesizes import A4

import os
import io

st.set_page_config(page_title="NeuroCardiac AI Twin", layout="wide")

st.title("🧠❤️ NeuroCardiac AI Digital Twin")
st.markdown("### Real-Time Brain–Heart Intelligence System")

# 1) Patient name input
patient_name = st.text_input("Patient Name", placeholder="Enter patient name...")

# 2) Existing ECG record select (better: auto-detect .hea files)
import glob
available_records = sorted({os.path.splitext(f)[0] for f in glob.glob("*.hea")})
if not available_records:
    available_records = ["100", "101"]  # fallback

record_name = st.selectbox("Select ECG Record", available_records)

# Run analysis
if st.button("Activate Digital Twin"):
    if not patient_name.strip():
        st.warning("Please enter Patient Name before running.")
        st.stop()

    try:
        result = analyze_ecg(record_name)
    except Exception as e:
        st.error(f"ECG analysis failed for record {record_name}. Error: {e}")
        st.stop()

    # ---------------- METRICS DISPLAY ----------------
    st.subheader("🩺 Cardiac Metrics")
    col1, col2, col3 = st.columns(3)
    col1.metric("Heart Rate (BPM)", result["Average_HR"])
    col2.metric("RMSSD", result["RMSSD"])
    col3.metric("SDNN", result["SDNN"])

    st.subheader("🧠 EEG Metrics")
    col4, col5, col6 = st.columns(3)
    col4.metric("Alpha Power", result["Alpha_Power"])
    col5.metric("Beta Power", result["Beta_Power"])
    col6.metric("Stress Index", result["Stress_Index"])

    st.subheader("🔗 AI Risk Intelligence")
    col7, col8 = st.columns(2)
    col7.metric("Coupling Index", result["Coupling_Index"])
    col8.metric("ML Status", result["Status"])
    st.progress(int(result["Risk_Score"]))

    # ---------------- ECG PLOT (for UI + PDF) ----------------
    st.subheader("📈 ECG Signal (Preview)")
    fig, ax = plt.subplots(figsize=(10, 3))
    sig = result["Signal"]
    ax.plot(sig[:2000])
    ax.set_title(f"ECG Signal - Record {record_name}")
    ax.set_ylim(-3, 3)
    st.pyplot(fig)

    # ---------------- Summary text ----------------
    summary = f"""
Patient: {patient_name}
Record: {record_name}

Summary:
- Heart Rate: {result["Average_HR"]} BPM
- RMSSD: {result["RMSSD"]}
- SDNN: {result["SDNN"]}
- Stress Index: {result["Stress_Index"]}
- Risk Score: {result["Risk_Score"]}
- Status: {result["Status"]}
"""
    st.subheader("📝 Summary")
    st.text(summary)

    # ---------------- PDF DOWNLOAD ----------------
    if st.button("📄 Download Patient Report (PDF)"):
        pdf_file = f"{patient_name.replace(' ', '_')}_NeuroCardiac_Report.pdf"

        # Save ECG plot to image bytes (PNG) so we can embed in PDF
        img_buffer = io.BytesIO()
        fig.savefig(img_buffer, format="png", dpi=180, bbox_inches="tight")
        img_buffer.seek(0)

        doc = SimpleDocTemplate(pdf_file, pagesize=A4)
        elements = []
        styles = getSampleStyleSheet()

        elements.append(Paragraph("<b>NeuroCardiac Digital Twin Report</b>", styles["Title"]))
        elements.append(Spacer(1, 0.2 * inch))

        elements.append(Paragraph(f"<b>Patient Name:</b> {patient_name}", styles["Normal"]))
        elements.append(Paragraph(f"<b>ECG Record:</b> {record_name}", styles["Normal"]))
        elements.append(Spacer(1, 0.2 * inch))

        # Add ECG image to PDF
        # reportlab Image can take a file path OR a file-like object
        ecg_img = Image(img_buffer, width=6.5*inch, height=2.0*inch)
        elements.append(ecg_img)
        elements.append(Spacer(1, 0.2 * inch))

        # Add metrics table
        data = [
            ["Metric", "Value"],
            ["Average HR", str(result["Average_HR"])],
            ["RMSSD", str(result["RMSSD"])],
            ["SDNN", str(result["SDNN"])],
            ["Alpha Power", str(result["Alpha_Power"])],
            ["Beta Power", str(result["Beta_Power"])],
            ["Stress Index", str(result["Stress_Index"])],
            ["Coupling Index", str(result["Coupling_Index"])],
            ["Risk Score", str(result["Risk_Score"])],
            ["Status", str(result["Status"])],
        ]
        elements.append(Table(data))
        elements.append(Spacer(1, 0.2 * inch))

        # Add summary paragraph
        elements.append(Paragraph("<b>Clinical Summary (Auto-generated):</b>", styles["Heading3"]))
        elements.append(Paragraph(summary.replace("\n", "<br/>"), styles["Normal"]))

        doc.build(elements)

        with open(pdf_file, "rb") as f:
            st.download_button(
                label="⬇ Click Here to Download",
                data=f,
                file_name=pdf_file,
                mime="application/pdf"
            )

        os.remove(pdf_file)