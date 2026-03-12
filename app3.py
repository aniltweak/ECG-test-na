"""
app3.py — Option 3: Risk stratification output format (Single label / Structured / Both)

What this app does
------------------
- Demonstrates ONLY how you present risk stratification results in the UI.
- It supports 3 display styles:
  1) Single combined label (easy for users)
  2) Structured fields (best for analytics/integration)
  3) Both (recommended)

When to use
-----------
- You want to decide what your final app should show + what should go into the PDF.

Requirements / dependencies
---------------------------
- streamlit only (this file uses demo values)
- In real app, these values should come from ecg_processing.py stratification logic.

How to run
----------
streamlit run app3.py
"""
import streamlit as st

st.set_page_config(page_title="NeuroCardiac - Risk Output", layout="wide")

st.title("Option 3 — Risk Output Format (app3.py)")
st.caption("Choose how to show ECG risk stratification results.")

risk_mode = st.radio(
    "Choose risk output format",
    ["Single Label", "Structured Fields", "Both"],
    horizontal=True,
)

# Demo outputs (in final system this comes from your risk-stratification function)
demo = {
    "risk_level": "Moderate",
    "condition_name": "Atrial Fibrillation (AFib)",
    "urgency": "Monitor",
    "final_label": "Moderate — Atrial Fibrillation (AFib) (Monitor)",
    "notes": "Irregular rhythm suspected; correlate clinically.",
}

st.subheader("Risk Result (demo)")

if risk_mode == "Single Label":
    st.metric("Risk", demo["final_label"])
    st.write("Notes:", demo["notes"])

elif risk_mode == "Structured Fields":
    c1, c2, c3 = st.columns(3)
    c1.metric("Risk Level", demo["risk_level"])
    c2.metric("Condition", demo["condition_name"])
    c3.metric("Clinical Urgency", demo["urgency"])
    st.write("Notes:", demo["notes"])

else:  # Both
    st.metric("Risk (Label)", demo["final_label"])
    c1, c2, c3 = st.columns(3)
    c1.metric("Risk Level", demo["risk_level"])
    c2.metric("Condition", demo["condition_name"])
    c3.metric("Clinical Urgency", demo["urgency"])
    st.write("Notes:", demo["notes"])

st.divider()
st.info(
    "In the final integrated app, these values should be computed from your ECG checks:\n"
    "- HR 60–100 normal\n"
    "- Rhythm Sinus Rhythm normal\n"
    "- PR 120–200 ms normal\n"
    "- QRS < 120 ms normal\n"
    "Then map to your risk table (Normal/Low/Moderate/High/Critical/Life-Threatening)."
)