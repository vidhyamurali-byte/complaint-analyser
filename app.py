import html
import pandas as pd
import streamlit as st
from analyzer import analyze, clean_text

st.set_page_config(page_title="Smart Complaint Analyzer", page_icon="💬", layout="centered")

st.markdown("""<style>
@import url('https://fonts.googleapis.com/css2?family=Sora:wght@600;700&family=DM+Sans:wght@400;500;700&display=swap');
.stApp{background:#eaf1fb;color:#14213d;color-scheme:light}
header[data-testid="stHeader"]{background:transparent}
.block-container{max-width:860px;padding-top:2.5rem}
.stApp p,.stApp label,.stApp li,.stApp input,.stApp textarea,.stApp button{font-family:'DM Sans',sans-serif}
.stApp p,.stApp label p,.stApp h3,[data-testid="stMetric"] *{color:#14213d}
.banner{position:relative;overflow:hidden;text-align:center;background:#16337a;border-radius:22px;padding:34px 24px 48px}
.banner h1{position:relative;font-family:'Sora',sans-serif;color:#fff;font-size:clamp(1.7rem,5vw,2.5rem);margin:6px 0;padding:0;line-height:1.2}
.banner .sub,.banner .ico{position:relative;color:#dbe7ff!important;margin:0}
.ico{font-size:1.9rem}
.s{position:absolute;display:block}
.c1{width:170px;height:170px;border:26px solid #3b82f6;border-radius:50%;top:-80px;left:-55px;opacity:.55}
.c2{width:74px;height:74px;background:#22d3ee;border-radius:50%;bottom:-44px;right:-18px;opacity:.45}
.t1{width:120px;height:104px;background:#60a5fa;top:-14px;right:-18px;opacity:.5;clip-path:polygon(50% 0,0 100%,100% 100%)}
.t2{width:46px;height:40px;background:#fbbf24;bottom:12px;left:22px;opacity:.85;clip-path:polygon(50% 0,0 100%,100% 100%)}
.stTabs [data-baseweb="tab-list"]{justify-content:center;gap:28px}
.stApp textarea,.stApp [data-baseweb="textarea"],.stApp [data-baseweb="base-input"]{background:#fff!important;color:#14213d!important}
[data-testid="stTextArea"] textarea::placeholder{color:#64748b}
.stApp button[kind="primary"],.stApp [data-testid="stBaseButton-primary"]{background:#e5484d;border:0;border-radius:10px;min-height:3rem}
.stApp [data-testid="stBaseButton-primary"] p{color:#fff;font-weight:700}
.stApp [data-testid="stBaseButton-secondary"],.stApp [data-testid="stFileUploaderDropzone"]{background:#fff;border:1px solid #b9c8e6;color:#14213d}
.stApp button:focus-visible{outline:3px solid #2563eb;outline-offset:2px}
.ticket{background:#fff;border-radius:16px;border-top:8px solid var(--p);padding:20px 24px;margin-top:8px}
.ticket q{display:block;font-size:1.15rem;margin-bottom:14px}
.row{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:12px;border-top:2px dashed #c7d4ee;padding-top:14px}
.row span{display:block;color:#52607a;font-size:.9rem}
.row b{font-family:'Sora',sans-serif;font-size:1.15rem}
.row b.pr{color:var(--p)}
.act{margin-top:16px;background:#eef4ff;border-radius:10px;padding:12px 14px}
.stApp p.foot{text-align:center;color:#52607a;font-size:.85rem;margin-top:36px}
</style>
<div class="banner"><i class="s c1"></i><i class="s c2"></i><i class="s t1"></i><i class="s t2"></i>
<div class="ico">💬 🔍 📊</div><h1>Smart Customer Complaint Analyzer</h1>
<p class="sub">Paste a complaint and see what it is about, how urgent it is and what to do next.</p></div>
""", unsafe_allow_html=True)

COLORS = {"High": "#c62828", "Medium": "#a35200", "Low": "#1b7a43"}
EXAMPLES = {"💳 Double charge": "My payment was deducted twice.",
            "🛠️ Broken item": "My product arrived broken.",
            "📦 Late delivery": "The delivery is delayed by five days.",
            "💰 Refund": "My refund has not been processed."}

st.session_state.setdefault("history", [])
st.session_state.setdefault("result", None)

def use_example(text):
    st.session_state.complaint = text
    st.session_state.result = None

single, bulk, dash = st.tabs(["✍️ Analyze", "📄 Upload CSV", "📊 Dashboard"])

with single:
    st.write("Try an example, or type your own complaint in English.")
    for col, (name, sample) in zip(st.columns(4), EXAMPLES.items()):
        col.button(name, on_click=use_example, args=(sample,), use_container_width=True)
    text = st.text_area("Customer complaint", key="complaint", height=120, placeholder="Type the complaint here")
    if st.button("Analyze complaint", type="primary", use_container_width=True):
        if clean_text(text):
            st.session_state.result = analyze(text)
            st.session_state.history.append(st.session_state.result)
        else:
            st.session_state.result = None
            st.warning("Type a complaint in English, then press Analyze complaint.")
    r = st.session_state.result
    if r:
        note = ""
        if r["Category"] == "Other" and r["Sentiment"] != "Positive":
            note = "<br><b>No category matched. Send this one for manual review.</b>"
        st.markdown(f"""<div class="ticket" style="--p:{COLORS[r['Priority']]}">
<q>{html.escape(" ".join(r['Complaint'].split()))}</q>
<div class="row"><div><span>Category</span><b>{r['Category']}</b></div>
<div><span>Sentiment</span><b>{r['Sentiment']}</b></div>
<div><span>Priority</span><b class="pr">{r['Priority']}</b></div></div>
<div class="act"><b>Next step:</b> {r['Solution']}{note}</div></div>""", unsafe_allow_html=True)

with bulk:
    st.write("Upload a CSV file with a column named **Customer_Complaint**.")
    file = st.file_uploader("CSV file", type="csv")
    if file:
        try:
            df = pd.read_csv(file)
        except Exception:
            df = None
        if df is None or "Customer_Complaint" not in df.columns:
            st.error("No Customer_Complaint column found. Add that column and upload again.")
        else:
            rows = [analyze(t) for t in df["Customer_Complaint"].dropna() if clean_text(t)]
            if not rows:
                st.warning("This file has no complaints.")
            else:
                result = pd.DataFrame(rows)
                st.dataframe(result, hide_index=True)
                st.download_button("Download report", result.to_csv(index=False), "complaint_analysis_report.csv", "text/csv")
                if st.button("Add to dashboard", type="primary"):
                    st.session_state.history.extend(rows)
                    st.success(f"Added {len(rows)} complaints. Open the Dashboard tab.")

with dash:
    if not st.session_state.history:
        st.write("No complaints yet. Analyze one, or upload a CSV file, to see the charts.")
    else:
        h = pd.DataFrame(st.session_state.history)
        a, b, c = st.columns(3)
        a.metric("Complaints", len(h))
        b.metric("High priority", int((h["Priority"] == "High").sum()))
        c.metric("Negative", int((h["Sentiment"] == "Negative").sum()))
        for name in ["Category", "Priority", "Sentiment"]:
            st.subheader(name)
            st.bar_chart(h[name].value_counts(), color="#2563eb", horizontal=True)
        st.dataframe(h, hide_index=True)

st.markdown('<p class="foot">AI Internship Project 2026. Please check results before acting on them.</p>', unsafe_allow_html=True)
