"""
app1.py — Option 1: ECG input via WFDB record selection (local records)

What this app does
------------------
- Streamlit UI to enter patient details and pick an ECG record from local WFDB files.
- Auto-detects records by scanning for *.hea in the current folder.
- Calls analyze_ecg(record_name) from ecg_processing.py.
- Displays returned metrics and a basic ECG plot preview.

When to use
-----------
- You already have WFDB records in the repo (e.g., 100.hea/100.dat, 101.hea/101.dat).
- You want a reliable offline demo without upload complexity.

Requirements / dependencies
---------------------------
- streamlit, wfdb, numpy, scipy, matplotlib, scikit-learn (whatever ecg_processing uses)
- WFDB files in the same folder as this app:
    <record>.hea and <record>.dat

How to run
----------
streamlit run app1.py

Notes
-----
- This file focuses on "Option 1 input" only. It does NOT implement Option 2 PR/QRS
  approaches or Option 3 risk-output formats beyond showing whatever analyze_ecg returns.
"""
import os
import glob
import time
import streamlit as st
import matplotlib.pyplot as plt

from ecg_processing import analyze_ecg

st.set_page_config(page_title="NeuroCardiac AI Twin - WFDB Select", layout="wide")

st.title("NeuroCardiac AI Digital Twin — WFDB Select (Option 1)")
st.caption("ECG input from local WFDB records (*.hea/*.dat).")

# -------------------- Patient Inputs --------------------
st.subheader("Patient Details")
c1, c2, c3, c4 = st.columns(4)
patient_name = c1.text_input("Patient Name *")
father_name = c2.text_input("Father Name *")
patient_sex = c3.selectbox("Sex *", ["Male", "Female", "Other"])
contact = c4.text_input("Contact *", placeholder="+1... or 9xxxxxxxxx")

# -------------------- WFDB record selection --------------------
st.subheader("ECG Input (WFDB)")
hea_files = glob.glob("*.hea")
available_records = sorted({os.path.splitext(f)[0] for f in hea_files})

if not available_records:
    st.error("No WFDB records found. Put files like 100.hea and 100.dat in this folder.")
    st.stop()

record_name = st.selectbox("Select ECG record", available_records)

if "analysis_result" not in st.session_state:
    st.session_state["analysis_result"] = None
if "analysis_record" not in st.session_state:
    st.session_state["analysis_record"] = None

# -------------------- Analyze --------------------
if st.button("Analyze (Option 1)"):
    missing = []
    if not patient_name.strip():
        missing.append("Patient Name")
    if not father_name.strip():
        missing.append("Father Name")
    if not contact.strip():
        missing.append("Contact")
    if missing:
        st.warning("Please fill: " + ", ".join(missing))
        st.stop()

    with st.spinner(f"Analyzing record: {record_name}"):
        try:
            result = analyze_ecg(record_name)
        except Exception as e:
            st.error(f"ECG analysis failed for record {record_name}. Error: {e}")
            st.stop()

    st.session_state["analysis_result"] = result
    st.session_state["analysis_record"] = record_name

    st.success("Analysis completed.")

# -------------------- Show results --------------------
result = st.session_state.get("analysis_result")
analysis_record = st.session_state.get("analysis_record")

if result:
    st.subheader("Metrics Returned by ecg_processing.analyze_ecg()")
    st.json({k: v for k, v in result.items() if k not in ("Signal", "Peaks")})

    sig = result.get("Signal")
    if sig is not None:
        st.subheader("ECG Plot Preview")
        window = min(2000, len(sig))
        fig, ax = plt.subplots(figsize=(10, 3))
        ax.plot(sig[:window])
        ax.set_title(f"ECG waveform - record {analysis_record}")
        ax.set_ylim(-3, 3)
        st.pyplot(fig)

    # Optional small "streaming" preview
    st.subheader("Optional: Simulated streaming preview")
    live = st.checkbox("Enable simulated streaming", value=False)
    if live and sig is not None:
        fig, ax = plt.subplots(figsize=(10, 3))
        placeholder = st.empty()
        for i in range(0, min(window, 2000), 200):
            ax.clear()
            ax.plot(sig[i:i + 200])
            ax.set_ylim(-3, 3)
            ax.set_title(f"Streaming window {i}:{i+200}")
            placeholder.pyplot(fig)
            time.sleep(0.15)