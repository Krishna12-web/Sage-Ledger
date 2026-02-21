import streamlit as st
import yfinance as yf
import plotly.graph_objects as go
from groq import Groq
import os
from dotenv import load_dotenv

# 1. SETUP
load_dotenv()
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

# BRANDING: Page Title (Browser Tab)
st.set_page_config(page_title="Sage Ledger | Financial Intelligence", layout="wide")

# Professional Dark Theme CSS
st.markdown("""
    <style>
    .main { background-color: #0e1117; color: white; }
    .stMetric { background-color: #161b22; padding: 15px; border-radius: 10px; border: 1px solid #30363d; }
    [data-testid="stMetricValue"] { color: #00d4ff; }
    .report-box { padding: 25px; border-radius: 10px; background-color: #0d1117; border: 1px solid #00d4ff; line-height: 1.6; }
    h1, h2, h3 { color: #00d4ff; }
    </style>
    """, unsafe_allow_html=True)

# 2. SAFE DATA ENGINE
def get_financial_summary(ticker):
    try:
        stock = yf.Ticker(ticker)
        info = stock.info
        hist = stock.history(period="1y")
        
        def s(key): return info.get(key, "N/A")

        return {
            "name": s("longName"),
            "hist": hist,
            "price": s("currentPrice"),
            "pe": s("trailingPE"),
            "growth": s("revenueGrowth"),
            "margin": s("profitMargins"),
            "debt": s("debtToEquity")
        }
    except Exception as e:
        return None

# 3. SIDEBAR (Sage Ledger Branding)
st.sidebar.markdown("# 🛡️ Sage Ledger")
st.sidebar.caption("Digital Junior Equity Analyst")
st.sidebar.markdown("---")
t1 = st.sidebar.text_input("Primary Ticker", "NVDA").upper().strip()
t2 = st.sidebar.text_input("Comparison Ticker", "AAPL").upper().strip()
stress_scenario = st.sidebar.text_area("Stress Scenario", "Sudden 5% Interest Rate Spike")
st.sidebar.markdown("---")
st.sidebar.info("Sage Ledger is currently utilizing Llama 3.3 for deep reasoning.")

# 4. MAIN INTERFACE
st.title("🛡️ Sage Ledger: Equity Analysis Engine")
st.markdown(f"**Research Terminal** | Strategic Comparison: `{t1}` vs `{t2}`")

d1 = get_financial_summary(t1)
d2 = get_financial_summary(t2)

if d1 and d2:
    tab1, tab2, tab3 = st.tabs(["📊 Market Overview", "🧠 Sage's Analysis", "🛡️ Risk Assessment"])

    with tab1:
        c1, c2, c3, c4 = st.columns(4)
        def fmt_pct(val):
            return f"{round(val * 100, 2)}%" if isinstance(val, (int, float)) else "N/A"

        c1.metric(f"{t1} Price", f"${d1['price']}", fmt_pct(d1['growth']))
        c2.metric(f"{t2} Price", f"${d2['price']}", fmt_pct(d2['growth']))
        c3.metric(f"{t1} PE Ratio", d1['pe'])
        c4.metric(f"{t2} PE Ratio", d2['pe'])

        st.markdown(f"### 📈 {t1} vs {t2} Performance")
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=d1['hist'].index, y=d1['hist']['Close'], name=t1, line=dict(color='#00d4ff')))
        fig.add_trace(go.Scatter(x=d2['hist'].index, y=d2['hist']['Close'], name=t2, line=dict(color='#ffffff')))
        fig.update_layout(template="plotly_dark", height=450, margin=dict(l=0, r=0, t=20, b=0))
        st.plotly_chart(fig, use_container_width=True)

    with tab2:
        if st.button("Generate Sage Ledger Memo"):
            with st.spinner("Sage Ledger is calculating..."):
                clean_d1 = {k: v for k, v in d1.items() if k != 'hist'}
                clean_d2 = {k: v for k, v in d2.items() if k != 'hist'}
                
                # Personifying the AI as Sage Ledger
                prompt = f"""
                You are Sage Ledger, a world-class Digital Junior Equity Analyst. 
                Write a formal investment memo comparing {t1} and {t2}.
                Data {t1}: {clean_d1}
                Data {t2}: {clean_d2}
                
                Structure your report with:
                1. Sage Ledger's Executive Summary
                2. Comparative Moat Analysis
                3. Final Conviction Pick
                
                Sign the report at the end as 'Sage Ledger'.
                """
                response = client.chat.completions.create(
                    model="llama-3.3-70b-versatile",
                    messages=[{"role": "user", "content": prompt}]
                )
                st.markdown(f'<div class="report-box">{response.choices[0].message.content}</div>', unsafe_allow_html=True)

    with tab3:
        st.warning(f"Sage Ledger Stress Mode: {stress_scenario}")
        if st.button("🔥 Run Stress Test"):
            with st.spinner("Simulating market pressure..."):
                stress_prompt = f"You are Sage Ledger, a Risk Strategist. How do {t1} and {t2} survive: {stress_scenario}? Use their debt data: {d1['debt']} vs {d2['debt']}."
                stress_res = client.chat.completions.create(
                    model="llama-3.3-70b-versatile",
                    messages=[{"role": "user", "content": stress_prompt}]
                )
                st.markdown(f'<div class="report-box">{stress_res.choices[0].message.content}</div>', unsafe_allow_html=True)
else:
    st.warning("Please ensure both tickers are valid and check your internet connection.")