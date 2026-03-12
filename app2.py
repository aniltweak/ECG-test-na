"""
app2.py — Option 2: PR/QRS method selection (Auto Estimated / Manual / Hybrid)

What this app does
------------------
- Demonstrates ONLY the "PR Interval + QRS Duration" input strategy.
- It lets you choose one of three modes:
  1) Auto-estimated (expects ecg_processing to provide pr_ms and qrs_ms)
  2) Manual input (you type PR/QRS values)
  3) Hybrid (auto-fill from analysis, but you can edit)

When to use
-----------
- You are deciding how you want PR/QRS in your project.
- This is a UI/logic template; you will merge this into your final app later.

Requirements / dependencies
---------------------------
- streamlit
- If you want auto/hybrid: ecg_processing.analyze_ecg() must return pr_ms and qrs_ms
  (or similar keys).

How to run
----------
streamlit run app2.py

Notes
-----
- This file uses a simple "demo" dictionary for analysis_result if none exists.
- In the final integrated app, you will pass real results from analyze_ecg().
"""
import streamlit as st

st.set_page_config(page_title="NeuroCardiac - PR/QRS Mode", layout="wide")

st.title("Option 2 — PR Interval & QRS Duration Mode (app2.py)")
st.caption("Choose how PR and QRS values are obtained: Auto / Manual / Hybrid.")

# In real app, you will set this after ECG analysis.
# Here we fake it so the UI is testable.
demo_result = {"pr_ms": 180.0, "qrs_ms": 95.0, "rhythm": "Sinus Rhythm"}

pr_qrs_mode = st.radio(
    "Choose PR/QRS mode",
    ["Auto (Estimated)", "Manual", "Hybrid (Auto + Edit)"],
    horizontal=True,
)

st.subheader("PR/QRS Inputs")

auto_pr = demo_result.get("pr_ms")
auto_qrs = demo_result.get("qrs_ms")

if pr_qrs_mode == "Auto (Estimated)":
    st.info("PR and QRS are computed automatically (estimated).")
    st.write(f"PR Interval (ms): {auto_pr}")
    st.write(f"QRS Duration (ms): {auto_qrs}")

elif pr_qrs_mode == "Manual":
    st.warning("PR and QRS are entered manually by the user/device report.")
    pr_ms = st.number_input("PR Interval (ms)", min_value=0.0, value=180.0, step=1.0)
    qrs_ms = st.number_input("QRS Duration (ms)", min_value=0.0, value=95.0, step=1.0)
    st.write("Manual values will be used for normal-range checks and stratification.")
    st.write({"pr_ms": pr_ms, "qrs_ms": qrs_ms})

else:  # Hybrid
    st.success("Auto-filled values shown; you can edit before report generation.")
    pr_ms = st.number_input("PR Interval (ms) [auto-filled]", min_value=0.0, value=float(auto_pr or 0.0), step=1.0)
    qrs_ms = st.number_input("QRS Duration (ms) [auto-filled]", min_value=0.0, value=float(auto_qrs or 0.0), step=1.0)
    st.write("Edited values will be used.")
    st.write({"pr_ms": pr_ms, "qrs_ms": qrs_ms})

st.subheader("Normal range check (demo)")
st.write(
    {
        "PR normal (120–200 ms)": "Normal" if 120 <= float(auto_pr or 0) <= 200 else "Abnormal",
        "QRS normal (<120 ms)": "Normal" if float(auto_qrs or 0) < 120 else "Abnormal",
    }
)