import pandas as pd
import streamlit as st
from analyzer import analyze, clean_text

st.set_page_config(page_title="Smart Complaint Analyzer", page_icon="📨", layout="wide")
st.title("Smart Customer Complaint Analyzer")
st.caption("Sorts a complaint by category, sentiment and priority, and suggests an action. Please check results before acting.")

if "history" not in st.session_state:
    st.session_state.history = []

single, bulk, dash = st.tabs(["Analyze a complaint", "Upload CSV", "Dashboard"])

with single:
    st.markdown("**How to use:** 1. Type a complaint or pick an example. 2. Press **Analyze**. 3. Read the result.")
    examples = ["", "My payment was deducted twice.", "My product arrived broken.",
                "The delivery is delayed by five days.", "I received the wrong mobile phone.",
                "My refund has not been processed."]
    example = st.selectbox("Try an example (optional)", examples)
    text = st.text_area("Customer complaint (in English)", value=example, placeholder="Type the complaint here", height=120)
    if st.button("Analyze", type="primary"):
        if not clean_text(text):
            st.warning("Please type a complaint in English.")
        else:
            r = analyze(text)
            st.session_state.history.append(r)
            a, b, c = st.columns(3)
            a.metric("Category", r["Category"])
            b.metric("Sentiment", r["Sentiment"])
            c.metric("Priority", r["Priority"])
            show = {"High": st.error, "Medium": st.warning, "Low": st.info}[r["Priority"]]
            show("Suggested action: " + r["Solution"])
            if r["Category"] == "Other" and r["Sentiment"] != "Positive":
                st.info("No category matched. Send this one for manual review.")

with bulk:
    st.write("Upload a CSV with a column named **Customer_Complaint** (your dataset.csv works).")
    file = st.file_uploader("CSV file", type="csv")
    if file:
        try:
            df = pd.read_csv(file)
        except Exception:
            df = None
        if df is None or "Customer_Complaint" not in df.columns:
            st.error("Could not find a Customer_Complaint column in this file.")
        else:
            rows = [analyze(t) for t in df["Customer_Complaint"].dropna() if clean_text(t)]
            if not rows:
                st.warning("The file has no complaints.")
            else:
                result = pd.DataFrame(rows)
                st.dataframe(result, hide_index=True)
                st.download_button("Download report", result.to_csv(index=False), "complaint_analysis_report.csv", "text/csv")
                if st.button("Add to dashboard"):
                    st.session_state.history.extend(rows)
                    st.success(f"Added {len(rows)} complaints.")

with dash:
    if not st.session_state.history:
        st.write("Analyze some complaints to see the charts.")
    else:
        h = pd.DataFrame(st.session_state.history)
        a, b = st.columns(2)
        a.metric("Total complaints", len(h))
        b.metric("High priority", int((h["Priority"] == "High").sum()))
        for col, name in zip(st.columns(3), ["Category", "Priority", "Sentiment"]):
            col.subheader(name)
            col.bar_chart(h[name].value_counts())
        st.dataframe(h, hide_index=True)
