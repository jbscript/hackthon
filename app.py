import os
import streamlit as st
from agent.graph import run_investigation
from data.mock_transactions import get_transaction_details

st.set_page_config(
    page_title="U.S. Bank AI Fraud Investigation Dashboard",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom Styling for U.S. Bank Modern Aesthetic
st.markdown("""
<style>
    /* Dark Slate / Navy background styling */
    .stApp {
        background-color: #0d131e;
        color: #f1f5f9;
        font-family: 'Inter', system-ui, -apple-system, sans-serif;
    }
    
    /* Header Card */
    .main-header {
        background: linear-gradient(135deg, #002d62 0%, #00509d 50%, #001233 100%);
        padding: 24px 32px;
        border-radius: 14px;
        color: white;
        margin-bottom: 24px;
        box-shadow: 0 10px 25px -5px rgba(0, 45, 98, 0.4);
        border: 1px solid rgba(255, 255, 255, 0.1);
    }
    
    .main-header h1 {
        margin: 0;
        font-size: 2.2rem;
        font-weight: 700;
        letter-spacing: -0.5px;
        color: #ffffff;
    }
    
    .main-header p {
        margin-top: 6px;
        margin-bottom: 0;
        color: #cbd5e1;
        font-size: 1.05rem;
    }
    
    /* Card Component */
    .investigation-card {
        background-color: #162032;
        border: 1px solid #2d3f5e;
        border-radius: 12px;
        padding: 24px;
        margin-bottom: 20px;
        box-shadow: 0 4px 12px rgba(0,0,0,0.3);
    }
    
    /* Risk Badges */
    .badge-high {
        background-color: rgba(239, 68, 68, 0.2);
        color: #f87171;
        border: 1px solid #ef4444;
        padding: 6px 16px;
        border-radius: 20px;
        font-weight: 700;
        font-size: 1.1rem;
        display: inline-block;
    }
    
    .badge-medium {
        background-color: rgba(245, 158, 11, 0.2);
        color: #fbbf24;
        border: 1px solid #f59e0b;
        padding: 6px 16px;
        border-radius: 20px;
        font-weight: 700;
        font-size: 1.1rem;
        display: inline-block;
    }

    .badge-low {
        background-color: rgba(16, 185, 129, 0.2);
        color: #34d399;
        border: 1px solid #10b981;
        padding: 6px 16px;
        border-radius: 20px;
        font-weight: 700;
        font-size: 1.1rem;
        display: inline-block;
    }
    
    /* Metric pill */
    .metric-pill {
        background: #1e293b;
        border: 1px solid #334155;
        border-radius: 8px;
        padding: 12px 16px;
        text-align: center;
    }
    
    .metric-pill .val {
        font-size: 1.4rem;
        font-weight: 700;
        color: #38bdf8;
    }
    
    .metric-pill .lbl {
        font-size: 0.8rem;
        color: #94a3b8;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }

    /* Policy quote box */
    .policy-box {
        background-color: #0f172a;
        border-left: 4px solid #38bdf8;
        padding: 14px 18px;
        border-radius: 6px;
        margin-top: 10px;
        font-size: 0.95rem;
        color: #e2e8f0;
    }

    /* Finding item */
    .finding-item {
        background-color: #1e293b;
        border-left: 3px solid #64748b;
        padding: 10px 14px;
        border-radius: 4px;
        margin-bottom: 8px;
        font-size: 0.95rem;
    }
</style>
""", unsafe_allow_html=True)

# Header Section
st.markdown("""
<div class="main-header">
    <div style="display: flex; justify-content: space-between; align-items: center;">
        <div>
            <h1>🛡️ U.S. Bank AI Fraud Investigation Dashboard</h1>
            <p>Agentic Risk Assessment · Function Calling (DB Lookup) · Policy RAG Grounding (ChromaDB)</p>
        </div>
        <div>
            <span style="background: rgba(255,255,255,0.15); padding: 6px 14px; border-radius: 20px; font-size: 0.85rem;">
                ⚡ Live OpenAI API Connection
            </span>
        </div>
    </div>
</div>
""", unsafe_allow_html=True)

# Sidebar System Info
with st.sidebar:
    st.header("⚙️ Live Model Configuration")
    
    api_key = os.getenv("OPENAI_API_KEY")
    if api_key:
        masked_key = f"{api_key[:12]}...{api_key[-4:]}"
        st.success(f"**OpenAI API Key Active**\n\n`{masked_key}`")
    else:
        st.error("**Missing OPENAI_API_KEY**")

    st.subheader("📚 Policy RAG Database")
    st.markdown("""
    - **Policy Manual**: U.S. Bank Enterprise Risk (2026.2)
    - **Indexed Sections**:
      - `Sec 4.2`: Impossible Travel Velocity
      - `Sec 5.3`: Tor Exit Nodes & Anonymizing Proxies
    - **Vector Store**: Native ChromaDB persistent embeddings
    """)

    st.divider()
    st.caption("U.S. Bank AI Hackathon 2026 Submission")

# Main Content Layout
col_input, col_preset = st.columns([2, 1])

with col_input:
    selected_id = st.text_input("Enter Transaction ID to Investigate", value="TXN_99812", placeholder="e.g. TXN_99812")

with col_preset:
    st.markdown("<label style='font-size: 0.85rem; color: #94a3b8;'>Quick Select Demo Data:</label>", unsafe_allow_html=True)
    c1, c2 = st.columns(2)
    if c1.button("🔴 TXN_99812\n(High Risk)", use_container_width=True):
        selected_id = "TXN_99812"
    if c2.button("🟢 TXN_99811\n(Low Risk)", use_container_width=True):
        selected_id = "TXN_99811"

st.markdown("<br>", unsafe_allow_html=True)

if selected_id:
    # First show raw table preview
    raw_data = get_transaction_details(selected_id.strip())
    if not raw_data:
        st.error(f"❌ Transaction '{selected_id}' not found in database (Table A / Table B). Please try TXN_99812 or TXN_99811.")
    else:
        txn = raw_data["transaction"]
        usr = raw_data["customer_profile"]
        
        # Display Transaction & Customer Summary bar
        st.subheader("📊 Database Snapshot (Table A & Table B Lookup)")
        m1, m2, m3, m4, m5 = st.columns(5)
        with m1:
            st.markdown(f'<div class="metric-pill"><div class="val">${txn.get("amount", 0):,.2f}</div><div class="lbl">Amount ({txn.get("currency")})</div></div>', unsafe_allow_html=True)
        with m2:
            st.markdown(f'<div class="metric-pill"><div class="val">{txn.get("location")}</div><div class="lbl">Merchant Location</div></div>', unsafe_allow_html=True)
        with m3:
            st.markdown(f'<div class="metric-pill"><div class="val">{usr.get("home_city")}</div><div class="lbl">Customer Home City</div></div>', unsafe_allow_html=True)
        with m4:
            proxy_str = "🔴 Proxy/Tor" if txn.get("ip_is_proxy") else "🟢 Residential"
            st.markdown(f'<div class="metric-pill"><div class="val">{proxy_str}</div><div class="lbl">IP Status</div></div>', unsafe_allow_html=True)
        with m5:
            st.markdown(f'<div class="metric-pill"><div class="val">${usr.get("avg_transaction_amt", 0):,.0f}</div><div class="lbl">Customer Avg Txn</div></div>', unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)

        # Trigger Investigation
        with st.spinner("🤖 Calling live OpenAI API (`https://api.openai.com/v1/chat/completions`) & executing LangGraph tools..."):
            try:
                investigation_result = run_investigation(selected_id.strip())
            except Exception as err:
                st.error(f"❌ Live OpenAI API Execution Failed: {str(err)}")
                st.stop()
        
        parsed = investigation_result.get("parsed", {})
        trace = investigation_result.get("trace", [])
        net_inspector = investigation_result.get("network_inspector", {})

        # Display Investigation Output Card
        st.subheader("📋 Agentic Fraud Investigation Report")
        
        risk_rating = parsed.get("risk_rating", "MEDIUM").upper()
        risk_score = parsed.get("risk_score", 50)
        
        if risk_rating == "HIGH":
            badge_html = f'<span class="badge-high">🔴 HIGH RISK (Score: {risk_score}/100)</span>'
        elif risk_rating == "LOW":
            badge_html = f'<span class="badge-low">🟢 LOW RISK (Score: {risk_score}/100)</span>'
        else:
            badge_html = f'<span class="badge-medium">🟡 MEDIUM RISK (Score: {risk_score}/100)</span>'

        card_html = f"""<div class="investigation-card">
<div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 16px;">
<div>
<h3 style="margin:0; color:#ffffff;">Transaction #{parsed.get('transaction_id', selected_id)}</h3>
<span style="color: #94a3b8; font-size: 0.9rem;">Customer: {parsed.get('customer_name', usr.get('full_name', 'Unknown'))}</span>
</div>
<div>
{badge_html}
</div>
</div>
<div style="font-size: 1.05rem; line-height: 1.5; color: #cbd5e1; background: #0f172a; padding: 14px; border-radius: 8px; border: 1px solid #1e293b;">
<strong>Executive Summary:</strong><br>{parsed.get('summary_narrative', 'Investigation complete.')}
</div>
</div>"""
        st.html(card_html)

        # Key Findings & Policy Citations Split View
        col_findings, col_citations = st.columns(2)

        with col_findings:
            st.markdown("### 🔍 Key Findings (Structured Analysis)")
            findings = parsed.get("key_findings", [])
            if findings:
                for f in findings:
                    st.html(f'<div class="finding-item">📌 {f}</div>')
            else:
                st.info("No explicit findings recorded.")

        with col_citations:
            st.markdown("### 📜 Policy Compliance & RAG Grounding")
            sections = parsed.get("matched_policy_sections", [])
            if sections:
                st.markdown(f"**Matched Policy Rules**: `{'`, `'.join(sections)}`")
            
            quotes = parsed.get("policy_quotes", [])
            if quotes:
                for q in quotes:
                    st.html(f'<div class="policy-box">📖 <em>"{q}"</em></div>')
            else:
                st.caption("No policy citations extracted.")

        # Network Inspector & Tool Trace
        st.markdown("<br>", unsafe_allow_html=True)
        col_t1, col_t2 = st.columns(2)

        with col_t1:
            with st.expander("🌐 Live Server-Side OpenAI HTTP Request Telemetry", expanded=True):
                st.markdown("""
                > **Why is this HTTP call not visible in Browser DevTools Network tab?**  
                > Streamlit is a server-side web application. The HTTP API call (`https://api.openai.com/v1/chat/completions`) is initiated by Python on the local backend server, not directly by your client browser DOM.
                """)
                st.json({
                    "target_endpoint": net_inspector.get("endpoint"),
                    "model_used": net_inspector.get("model"),
                    "request_latency_seconds": net_inspector.get("latency_seconds"),
                    "graph_message_turns": net_inspector.get("messages_count"),
                })

        with col_t2:
            with st.expander("🛠️ LangGraph Tool Call Execution Trajectory", expanded=True):
                st.json(trace)
