"""
AutoResearcher — Streamlit Frontend
─────────────────────────────────────
Premium dark-themed UI for the Autonomous Multi-Agent Research Assistant.
"""

import os
import time

import streamlit as st
from dotenv import load_dotenv

load_dotenv()

# ── Page config (must be first Streamlit call) ─────────────────────────────────
st.set_page_config(
    page_title="AutoResearcher · AI Literature Review",
    page_icon="🔬",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Custom CSS ─────────────────────────────────────────────────────────────────
st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&family=JetBrains+Mono:wght@400;500&display=swap');

/* ── Reset & base ── */
*, *::before, *::after { box-sizing: border-box; }

html, body, [data-testid="stAppViewContainer"] {
    font-family: 'Inter', sans-serif !important;
    background: #0a0a0f !important;
    color: #e2e8f0 !important;
}

[data-testid="stAppViewContainer"] {
    background: linear-gradient(135deg, #0a0a0f 0%, #0f0f1a 40%, #0d0d1f 100%) !important;
    min-height: 100vh;
}

/* ── Sidebar ── */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0f0f1e 0%, #12122a 100%) !important;
    border-right: 1px solid rgba(99, 102, 241, 0.2) !important;
}
[data-testid="stSidebar"] * { color: #cbd5e1 !important; }
[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3 { color: #a5b4fc !important; }

/* ── Hero header ── */
.hero {
    text-align: center;
    padding: 2.5rem 1rem 1.5rem;
}
.hero-badge {
    display: inline-block;
    background: linear-gradient(135deg, rgba(99,102,241,0.2), rgba(168,85,247,0.2));
    border: 1px solid rgba(99,102,241,0.4);
    border-radius: 100px;
    padding: 0.3rem 1rem;
    font-size: 0.75rem;
    font-weight: 600;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: #a5b4fc;
    margin-bottom: 1rem;
}
.hero h1 {
    font-size: 3rem;
    font-weight: 800;
    background: linear-gradient(135deg, #818cf8, #c084fc, #38bdf8);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    margin: 0 0 0.5rem;
    line-height: 1.1;
}
.hero p {
    font-size: 1.05rem;
    color: #94a3b8;
    max-width: 560px;
    margin: 0 auto;
    line-height: 1.6;
}

/* ── Metric cards ── */
.metric-row { display: flex; gap: 1rem; margin: 1.5rem 0; flex-wrap: wrap; }
.metric-card {
    flex: 1; min-width: 140px;
    background: linear-gradient(135deg, rgba(99,102,241,0.1), rgba(168,85,247,0.07));
    border: 1px solid rgba(99,102,241,0.25);
    border-radius: 12px;
    padding: 1.2rem 1.5rem;
    text-align: center;
    transition: transform 0.2s, border-color 0.2s;
}
.metric-card:hover { transform: translateY(-2px); border-color: rgba(99,102,241,0.5); }
.metric-val { font-size: 2rem; font-weight: 700; color: #818cf8; line-height: 1; }
.metric-lbl { font-size: 0.75rem; color: #64748b; text-transform: uppercase; letter-spacing: 0.07em; margin-top: 0.4rem; }

/* ── Search input ── */
[data-testid="stTextInput"] input {
    background: rgba(15, 15, 30, 0.8) !important;
    border: 1px solid rgba(99,102,241,0.3) !important;
    border-radius: 12px !important;
    color: #e2e8f0 !important;
    font-size: 1rem !important;
    padding: 0.8rem 1.2rem !important;
    transition: border-color 0.2s, box-shadow 0.2s !important;
}
[data-testid="stTextInput"] input:focus {
    border-color: rgba(99,102,241,0.7) !important;
    box-shadow: 0 0 0 3px rgba(99,102,241,0.15) !important;
    outline: none !important;
}
[data-testid="stTextInput"] label { color: #94a3b8 !important; font-size: 0.85rem !important; font-weight: 500 !important; }

/* ── Buttons ── */
[data-testid="stButton"] button {
    background: linear-gradient(135deg, #6366f1, #8b5cf6) !important;
    color: white !important;
    border: none !important;
    border-radius: 10px !important;
    font-weight: 600 !important;
    font-size: 0.95rem !important;
    padding: 0.6rem 1.5rem !important;
    transition: all 0.2s !important;
    letter-spacing: 0.02em !important;
}
[data-testid="stButton"] button:hover {
    transform: translateY(-1px) !important;
    box-shadow: 0 8px 25px rgba(99,102,241,0.35) !important;
}
[data-testid="stButton"] button:active { transform: translateY(0) !important; }

/* ── Download button ── */
[data-testid="stDownloadButton"] button {
    background: linear-gradient(135deg, #0ea5e9, #6366f1) !important;
    color: white !important;
    border: none !important;
    border-radius: 10px !important;
    font-weight: 600 !important;
}

/* ── Status / spinner ── */
[data-testid="stStatusWidget"] {
    background: rgba(99,102,241,0.07) !important;
    border: 1px solid rgba(99,102,241,0.25) !important;
    border-radius: 12px !important;
}

/* ── Progress steps ── */
.step-item {
    display: flex;
    align-items: center;
    gap: 0.75rem;
    padding: 0.55rem 0.75rem;
    border-radius: 8px;
    margin-bottom: 0.35rem;
    font-size: 0.9rem;
    transition: background 0.3s;
}
.step-active   { background: rgba(99,102,241,0.15); color: #a5b4fc; }
.step-done     { background: rgba(16,185,129,0.1);  color: #6ee7b7; }
.step-pending  { color: #475569; }

/* ── Report display ── */
.report-container {
    background: rgba(15,15,30,0.6);
    border: 1px solid rgba(99,102,241,0.2);
    border-radius: 16px;
    padding: 2rem 2.5rem;
    margin-top: 1.5rem;
    line-height: 1.7;
}
.report-container h1 { font-size: 1.8rem; color: #818cf8; border-bottom: 1px solid rgba(99,102,241,0.3); padding-bottom: 0.75rem; }
.report-container h2 { font-size: 1.3rem; color: #a5b4fc; margin-top: 2rem; }
.report-container h3 { font-size: 1.05rem; color: #c4b5fd; }
.report-container a  { color: #38bdf8; }
.report-container table { width: 100%; border-collapse: collapse; margin: 1rem 0; font-size: 0.88rem; }
.report-container th { background: rgba(99,102,241,0.2); color: #a5b4fc; padding: 0.6rem 0.8rem; text-align: left; border: 1px solid rgba(99,102,241,0.2); }
.report-container td { padding: 0.5rem 0.8rem; border: 1px solid rgba(99,102,241,0.1); color: #cbd5e1; }
.report-container tr:hover td { background: rgba(99,102,241,0.06); }
.report-container code, .report-container pre { font-family: 'JetBrains Mono', monospace; background: rgba(0,0,0,0.3); border-radius: 6px; }
.report-container blockquote { border-left: 3px solid #6366f1; padding-left: 1rem; color: #94a3b8; }

/* ── Expander ── */
[data-testid="stExpander"] {
    background: rgba(15,15,30,0.5) !important;
    border: 1px solid rgba(99,102,241,0.2) !important;
    border-radius: 10px !important;
}

/* ── Slider, select, text-area ── */
[data-testid="stSlider"] > div > div > div > div { background: #6366f1 !important; }
[data-testid="stTextArea"] textarea {
    background: rgba(15,15,30,0.8) !important;
    border: 1px solid rgba(99,102,241,0.3) !important;
    color: #e2e8f0 !important;
    border-radius: 10px !important;
}

/* ── Scrollbar ── */
::-webkit-scrollbar { width: 6px; }
::-webkit-scrollbar-track { background: #0a0a0f; }
::-webkit-scrollbar-thumb { background: rgba(99,102,241,0.4); border-radius: 3px; }

/* ── Divider ── */
hr { border-color: rgba(99,102,241,0.15) !important; }

/* ── Alert / info boxes ── */
[data-testid="stAlert"] {
    background: rgba(99,102,241,0.1) !important;
    border: 1px solid rgba(99,102,241,0.3) !important;
    border-radius: 10px !important;
    color: #a5b4fc !important;
}
</style>
""",
    unsafe_allow_html=True,
)

# ── Session state defaults ─────────────────────────────────────────────────────
if "final_state" not in st.session_state:
    st.session_state.final_state = None
if "query_input" not in st.session_state:
    st.session_state.query_input = ""

# ── Sidebar ────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 🔬 AutoResearcher")
    st.markdown("*Autonomous Multi-Agent Literature Review*")
    st.divider()

    st.markdown("### ⚙️ Configuration")
    api_key = st.text_input(
        "Google Gemini API Key",
        type="password",
        value=os.getenv("GOOGLE_API_KEY", ""),
        help="Get a free key at https://aistudio.google.com/app/apikey",
        placeholder="AIza…",
    )

    st.divider()
    st.markdown("### 📚 Example Queries")
    examples = [
        "KV Cache Compression in Large Language Models",
        "Sparse Attention for Long Context LLMs",
        "Reinforcement Learning for LLM Reasoning",
        "Graph Neural Networks for Recommendation",
        "Vision-Language Models in Robotics",
        "Diffusion Models for Image Generation",
    ]
    for ex in examples:
        if st.button(ex, use_container_width=True, key=f"ex_{ex[:20]}"):
            st.session_state.query_input = ex
            st.rerun()

    st.divider()
    st.markdown("### 🛠️ Agent Pipeline")
    steps_info = [
        ("🧠", "Planner",    "Decomposes query into sub-searches"),
        ("🔍", "Search",     "arXiv + Semantic Scholar"),
        ("📄", "Retriever",  "PDF download / abstract fallback"),
        ("🔬", "Analyzer",   "Per-paper structured extraction"),
        ("⚖️", "Comparator", "Methodology comparison table"),
        ("💡", "Insight",    "Trends, gaps, future work"),
        ("📝", "Report",     "Structured Markdown report"),
    ]
    for icon, name, desc in steps_info:
        st.markdown(f"**{icon} {name}** — {desc}")

    st.divider()
    st.caption("Built with LangGraph · Gemini · arXiv · Semantic Scholar")

# ── Hero ───────────────────────────────────────────────────────────────────────
st.markdown(
    """
<div class="hero">
  <div class="hero-badge">🤖 Multi-Agent AI · LangGraph Orchestration</div>
  <h1>AutoResearcher</h1>
  <p>Enter any research topic and watch 7 specialized AI agents collaborate to
  produce a comprehensive, cited literature review — in minutes.</p>
</div>
""",
    unsafe_allow_html=True,
)

# ── Search bar ─────────────────────────────────────────────────────────────────
col_inp, col_btn = st.columns([5, 1])
with col_inp:
    query = st.text_input(
        "Research Query",
        value=st.session_state.query_input,
        placeholder="e.g., KV Cache Compression in Large Language Models",
        label_visibility="collapsed",
        key="main_query",
    )
with col_btn:
    run_btn = st.button("🚀 Research", type="primary", use_container_width=True)

st.caption(
    "💡 Tip: Be specific. The more precise your query, the better the paper selection."
)

# ── Pipeline execution ─────────────────────────────────────────────────────────
STEP_LABELS = {
    "planner":    ("🧠", "Planning research strategy…"),
    "search":     ("🔍", "Querying arXiv & Semantic Scholar…"),
    "retriever":  ("📄", "Fetching paper content…"),
    "analyzer":   ("🔬", "Analyzing each paper…"),
    "comparator": ("⚖️", "Building comparison table…"),
    "insight":    ("💡", "Extracting trends & gaps…"),
    "report":     ("📝", "Generating final report…"),
}

if run_btn:
    if not query.strip():
        st.error("⚠️ Please enter a research query.")
    elif not api_key.strip():
        st.error("⚠️ Please enter your Google Gemini API key in the sidebar.")
    else:
        os.environ["GOOGLE_API_KEY"] = api_key.strip()
        st.session_state.final_state = None  # reset previous result

        # Lazy import after API key is set
        try:
            from graph.workflow import build_graph, _initial_state
        except Exception as import_err:
            st.error(f"Import error: {import_err}")
            st.stop()

        initial = _initial_state(query.strip())
        completed_steps: list[str] = []

        with st.status("🔬 Running Research Pipeline…", expanded=True) as status:
            progress_placeholder = st.empty()

            def _render_steps(done: list, active: str | None = None):
                lines = []
                for key, (icon, label) in STEP_LABELS.items():
                    if key in done:
                        lines.append(f"✅ &nbsp; **{icon} {label.replace('…','')}** — done")
                    elif key == active:
                        lines.append(f"⏳ &nbsp; **{icon} {label}**")
                    else:
                        lines.append(f"◻️ &nbsp; {icon} {label.replace('…','')}")
                progress_placeholder.markdown("\n\n".join(lines))

            _render_steps([], active="planner")

            try:
                graph = build_graph()
                final_state: dict = dict(initial)

                for event in graph.stream(initial, stream_mode="updates"):
                    for node_name, node_updates in event.items():
                        completed_steps.append(node_name)
                        final_state.update(node_updates)
                        next_nodes = list(STEP_LABELS.keys())
                        next_idx = next_nodes.index(node_name) + 1 if node_name in next_nodes else len(next_nodes)
                        next_node = next_nodes[next_idx] if next_idx < len(next_nodes) else None
                        _render_steps(completed_steps, active=next_node)

                _render_steps(completed_steps, active=None)
                status.update(label="✅ Research complete!", state="complete")
                st.session_state.final_state = final_state

            except Exception as exc:
                status.update(label=f"❌ Pipeline error", state="error")
                st.error(f"**Error:** {exc}")
                with st.expander("🐛 Traceback"):
                    import traceback
                    st.code(traceback.format_exc(), language="python")

# ── Results display ────────────────────────────────────────────────────────────
if st.session_state.final_state:
    fs = st.session_state.final_state
    report      = fs.get("report", "")
    analyses    = fs.get("analyses") or []
    sub_queries = fs.get("sub_queries") or []
    papers      = fs.get("papers") or []
    logs        = fs.get("logs") or []

    st.divider()

    # Metrics row
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("📄 Papers Found",    len(papers))
    m2.metric("🔬 Papers Analyzed", len(analyses))
    m3.metric("🔎 Sub-queries",     len(sub_queries))
    m4.metric("📊 Report Length",   f"{len(report):,} chars")

    st.divider()

    # Action buttons
    btn_col1, btn_col2, btn_col3 = st.columns([2, 2, 4])
    with btn_col1:
        safe_q = (fs.get("query", "report") or "report")[:30].replace(" ", "_")
        st.download_button(
            label="📥 Download Report (.md)",
            data=report,
            file_name=f"{safe_q}_research_report.md",
            mime="text/markdown",
            use_container_width=True,
        )
    with btn_col2:
        if st.button("🗑️ Clear Results", use_container_width=True):
            st.session_state.final_state = None
            st.rerun()

    st.divider()

    # Tabs: Report | Papers | Logs
    tab_report, tab_papers, tab_logs = st.tabs(
        ["📋 Full Report", "📚 Papers Retrieved", "🪵 Pipeline Logs"]
    )

    with tab_report:
        if report:
            st.markdown(report)
        else:
            st.info("No report generated yet.")

    with tab_papers:
        if papers:
            for i, p in enumerate(papers, 1):
                with st.expander(f"**{i}. {p.get('title','Unknown')}** ({p.get('year','N/A')}) — *{p.get('source','').upper()}*"):
                    st.markdown(f"**Authors:** {', '.join((p.get('authors') or [])[:4])}")
                    st.markdown(f"**URL:** [{p.get('url','')}]({p.get('url','')})")
                    st.markdown(f"**Abstract:**\n\n{p.get('abstract','N/A')}")
        else:
            st.info("No papers retrieved.")

    with tab_logs:
        if logs:
            for log in logs:
                st.markdown(f"• {log}")
        else:
            st.info("No logs available.")

# ── Footer ─────────────────────────────────────────────────────────────────────
st.divider()
st.markdown(
    "<div style='text-align:center; color:#334155; font-size:0.78rem; padding:0.5rem 0 1rem;'>"
    "AutoResearcher · Powered by Google Gemini, LangGraph, arXiv & Semantic Scholar · "
    "Built for the IIT Bombay Learners' Space Capstone"
    "</div>",
    unsafe_allow_html=True,
)
