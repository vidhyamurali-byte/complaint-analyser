import pandas as pd
import streamlit as st
from analyzer import analyze, clean_text

st.set_page_config(page_title="Smart Complaint Analyzer", page_icon="📨", layout="wide")
st.markdown("""<style>
.stApp {background:linear-gradient(160deg,#dbeafe,#eff6ff 60%,#e0e7ff); color:#0f172a}
header[data-testid="stHeader"] {background:transparent}
.stApp label, .stApp label p, [data-testid="stMarkdownContainer"] p, [data-testid="stMetric"] *, .stTabs button p, .stApp h3 {color:#0f172a}
.stApp textarea, .stApp input, div[data-baseweb="select"] > div, [data-testid="stMetric"] {background:#fff !important; color:#0f172a !important}
[data-testid="stMetric"] {padding:12px 16px; border-radius:12px; border-left:6px solid #2563eb}
.banner {position:relative; overflow:hidden; text-align:center; padding:36px 20px; border-radius:20px; background:linear-gradient(120deg,#1e3a8a,#2563eb); margin-bottom:12px}
.banner h1, .banner div, .banner p {position:relative; color:#fff !important; margin:4px 0}
.shape {position:absolute; opacity:.18; background:#fff}
.c1 {width:140px; height:140px; border-radius:50%; top:-50px; left:-30px}
.c2 {width:90px; height:90px; border-radius:50%; bottom:-30px; right:14%}
.t1 {width:100px; height:90px; top:-10px; right:-10px; clip-path:polygon(50% 0,0 100%,100% 100%)}
.t2 {width:60px; height:52px; bottom:8px; left:16%; clip-path:polygon(50% 0,0 100%,100% 100%)}
</style>
<div class="banner">
<span class="shape c1"></span><span class="shape c2"></span><span class="shape t1"></span><span class="shape t2"></span>
<div style="font-size:2rem">💬 🔍 📊</div>
<h1>Smart Customer Complaint Analyzer</h1>
<p>Understand every complaint: category, sentiment, priority and next action</p>
</div>""", unsafe_allow_html=True)
st.caption("📦 Delivery · 🛠️ Product quality · 🔄 Wrong product · 💰 Refund · 💳 Payment. Please check results before acting.")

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
