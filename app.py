"""
Autonomous Technology Researcher — Web UI
Run with: streamlit run app.py
"""

import os
import re
import time
import streamlit as st
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

# ── Page Config ───────────────────────────────────────────────
st.set_page_config(
    page_title="Tech Researcher AI",
    page_icon="🔬",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Custom CSS ────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Mono:wght@400;700&family=Syne:wght@400;600;700;800&display=swap');

/* Base */
html, body, [class*="css"] {
    font-family: 'Syne', sans-serif;
}

/* Background */
.stApp {
    background: #0a0a0f;
    color: #e8e8f0;
}

/* Hide default streamlit elements */
#MainMenu, footer, header { visibility: hidden; }
.block-container { padding-top: 2rem; padding-bottom: 2rem; }

/* Hero title */
.hero-title {
    font-family: 'Syne', sans-serif;
    font-weight: 800;
    font-size: 3.2rem;
    line-height: 1.1;
    background: linear-gradient(135deg, #00ff88 0%, #00d4ff 50%, #7b61ff 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    margin-bottom: 0.3rem;
}

.hero-sub {
    font-family: 'Space Mono', monospace;
    font-size: 0.85rem;
    color: #555577;
    letter-spacing: 0.15em;
    text-transform: uppercase;
    margin-bottom: 2rem;
}

/* Input box */
.stTextInput > div > div > input {
    background: #12121a !important;
    border: 1px solid #2a2a3a !important;
    border-radius: 8px !important;
    color: #e8e8f0 !important;
    font-family: 'Syne', sans-serif !important;
    font-size: 1rem !important;
    padding: 0.75rem 1rem !important;
    transition: border-color 0.2s;
}
.stTextInput > div > div > input:focus {
    border-color: #00ff88 !important;
    box-shadow: 0 0 0 2px rgba(0,255,136,0.1) !important;
}

/* Buttons */
.stButton > button {
    background: linear-gradient(135deg, #00ff88, #00d4ff) !important;
    color: #0a0a0f !important;
    font-family: 'Syne', sans-serif !important;
    font-weight: 700 !important;
    font-size: 0.95rem !important;
    border: none !important;
    border-radius: 8px !important;
    padding: 0.65rem 1.5rem !important;
    transition: opacity 0.2s, transform 0.1s !important;
    width: 100%;
}
.stButton > button:hover {
    opacity: 0.9 !important;
    transform: translateY(-1px) !important;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background: #0e0e18 !important;
    border-right: 1px solid #1a1a2e !important;
}
[data-testid="stSidebar"] * {
    color: #aaaacc !important;
}

/* Status boxes */
.status-box {
    background: #12121a;
    border: 1px solid #2a2a3a;
    border-left: 3px solid #00ff88;
    border-radius: 8px;
    padding: 1rem 1.25rem;
    font-family: 'Space Mono', monospace;
    font-size: 0.82rem;
    color: #00ff88;
    margin: 0.5rem 0;
}

.status-box.searching { border-left-color: #00d4ff; color: #00d4ff; }
.status-box.writing   { border-left-color: #7b61ff; color: #7b61ff; }
.status-box.done      { border-left-color: #00ff88; color: #00ff88; }
.status-box.error     { border-left-color: #ff4466; color: #ff4466; }

/* Report container */
.report-container {
    background: #0e0e18;
    border: 1px solid #2a2a3a;
    border-radius: 12px;
    padding: 2rem 2.5rem;
    margin-top: 1.5rem;
}

/* Quick topic chips */
.topic-chip {
    display: inline-block;
    background: #12121a;
    border: 1px solid #2a2a3a;
    border-radius: 20px;
    padding: 0.3rem 0.9rem;
    font-size: 0.78rem;
    color: #aaaacc;
    cursor: pointer;
    margin: 0.2rem;
    font-family: 'Space Mono', monospace;
}

/* Metric cards */
.metric-row {
    display: flex;
    gap: 1rem;
    margin: 1.5rem 0;
}
.metric-card {
    flex: 1;
    background: #12121a;
    border: 1px solid #2a2a3a;
    border-radius: 10px;
    padding: 1rem;
    text-align: center;
}
.metric-val {
    font-size: 1.8rem;
    font-weight: 800;
    color: #00ff88;
    font-family: 'Space Mono', monospace;
}
.metric-label {
    font-size: 0.72rem;
    color: #555577;
    text-transform: uppercase;
    letter-spacing: 0.1em;
    margin-top: 0.2rem;
}

/* Divider */
hr { border-color: #1a1a2e !important; }

/* Selectbox / text area */
.stSelectbox > div, .stTextArea > div > div {
    background: #12121a !important;
    border-color: #2a2a3a !important;
    color: #e8e8f0 !important;
}

/* Success/error alerts */
.stAlert { border-radius: 8px !important; }
</style>
""", unsafe_allow_html=True)


# ── Helper functions ──────────────────────────────────────────
def get_llm():
    groq_key = os.getenv("GROQ_API_KEY", "").strip()
    openai_key = os.getenv("OPENAI_API_KEY", "").strip()
    if groq_key:
        from langchain_groq import ChatGroq
        return ChatGroq(
            api_key=groq_key,
            model_name=os.getenv("GROQ_MODEL_NAME", "llama-3.3-70b-versatile"),
            temperature=0,
        )
    elif openai_key:
        from langchain_openai import ChatOpenAI
        return ChatOpenAI(api_key=openai_key, model_name="gpt-3.5-turbo", temperature=0)
    else:
        raise ValueError("No API key found. Add GROQ_API_KEY to your .env file.")


def search_web(query: str) -> str:
    try:
        from duckduckgo_search import DDGS
        with DDGS() as ddgs:
            results = list(ddgs.text(query, max_results=5))
        if not results:
            return "No results found."
        output = ""
        for r in results:
            output += f"Title: {r.get('title','')}\nURL: {r.get('href','')}\nSummary: {r.get('body','')}\n\n"
        return output
    except Exception as e:
        return f"Search error: {e}"


def do_research(topic: str, progress_callback=None) -> str:
    queries = [
        f"{topic} latest developments 2024 2025",
        f"{topic} technical breakthroughs",
        f"{topic} real world applications use cases",
        f"{topic} challenges limitations risks",
        f"{topic} future predictions roadmap",
    ]
    all_results = ""
    for i, q in enumerate(queries):
        if progress_callback:
            progress_callback(f"🔍 Search {i+1}/5: {q[:60]}...")
        results = search_web(q)
        all_results += f"--- Query: {q} ---\n{results}\n"
        time.sleep(0.3)
    return all_results


def generate_report(topic: str, raw_research: str, llm) -> str:
    prompt = f"""You are a professional technology researcher and writer.

Based on the following web search results about "{topic}", write a comprehensive research report.

WEB SEARCH RESULTS:
{raw_research[:6000]}

Write a detailed markdown report following this EXACT structure:

# {topic}

## Overview
[Write 2-3 paragraphs explaining what this technology is and why it matters]

## Key Developments
- [Latest development 1 with detail]
- [Latest development 2 with detail]
- [Latest development 3 with detail]
- [Latest development 4 with detail]
- [Latest development 5 with detail]

## Technical Insights
[Write 2-3 paragraphs explaining how the technology works technically]

## Use Cases
[Write about real-world applications and examples]

## Challenges
- [Challenge or limitation 1]
- [Challenge or limitation 2]
- [Challenge or limitation 3]
- [Challenge or limitation 4]

## Future Scope
[Write 2 paragraphs about where this technology is headed in the next 3-5 years]

## Sources
[List all URLs found in the search results]

Write the full detailed report now."""

    from langchain_core.messages import HumanMessage
    response = llm.invoke([HumanMessage(content=prompt)])
    return response.content


def save_report(topic: str, report: str) -> str:
    os.makedirs("knowledge_repo", exist_ok=True)
    safe_name = re.sub(r"[^\w\s-]", "", topic.lower())
    safe_name = re.sub(r"\s+", "_", safe_name.strip())[:50]
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"knowledge_repo/{safe_name}_{timestamp}.md"
    with open(filename, "w", encoding="utf-8") as f:
        f.write(report)
    return filename


def count_reports():
    if not os.path.exists("knowledge_repo"):
        return 0
    return len([f for f in os.listdir("knowledge_repo") if f.endswith(".md")])


def list_reports():
    if not os.path.exists("knowledge_repo"):
        return []
    files = [f for f in os.listdir("knowledge_repo") if f.endswith(".md")]
    return sorted(files, reverse=True)


# ── Sidebar ───────────────────────────────────────────────────
with st.sidebar:
    st.markdown("### ⚙️ Configuration")
    st.markdown("---")

    groq_input = st.text_input(
        "GROQ API Key",
        value=os.getenv("GROQ_API_KEY", ""),
        type="password",
        help="Get free key at console.groq.com"
    )
    if groq_input:
        os.environ["GROQ_API_KEY"] = groq_input

    model_choice = st.selectbox(
        "Model",
        ["llama-3.3-70b-versatile", "llama-3.1-8b-instant", "mixtral-8x7b-32768", "gemma2-9b-it"],
        index=0
    )
    os.environ["GROQ_MODEL_NAME"] = model_choice

    st.markdown("---")
    st.markdown("### 📁 Knowledge Repo")
    report_count = count_reports()
    st.markdown(f"**{report_count}** report(s) saved")

    reports = list_reports()
    if reports:
        selected_report = st.selectbox("View saved report", ["— select —"] + reports)
        if selected_report != "— select —":
            with open(f"knowledge_repo/{selected_report}", "r", encoding="utf-8") as f:
                content = f.read()
            st.download_button(
                "⬇️ Download Report",
                data=content,
                file_name=selected_report,
                mime="text/markdown",
                use_container_width=True
            )

    st.markdown("---")
    st.markdown(
        "<div style='font-size:0.72rem;color:#444466;font-family:monospace'>"
        "Powered by LangChain + Groq<br>Search: DuckDuckGo (free)"
        "</div>",
        unsafe_allow_html=True
    )


# ── Main UI ───────────────────────────────────────────────────
st.markdown('<div class="hero-title">Tech Researcher AI</div>', unsafe_allow_html=True)
st.markdown('<div class="hero-sub">// Autonomous · Multi-Source · Structured Reports</div>', unsafe_allow_html=True)

# Stats row
col1, col2, col3 = st.columns(3)
with col1:
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-val">{report_count}</div>
        <div class="metric-label">Reports Generated</div>
    </div>""", unsafe_allow_html=True)
with col2:
    st.markdown("""
    <div class="metric-card">
        <div class="metric-val">5</div>
        <div class="metric-label">Web Searches / Run</div>
    </div>""", unsafe_allow_html=True)
with col3:
    st.markdown("""
    <div class="metric-card">
        <div class="metric-val">7</div>
        <div class="metric-label">Report Sections</div>
    </div>""", unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# Input row
col_input, col_btn = st.columns([5, 1])
with col_input:
    topic = st.text_input(
        "",
        placeholder="e.g. Quantum Computing, Generative AI, Edge AI and IoT...",
        label_visibility="collapsed"
    )
with col_btn:
    run = st.button("🚀 Research", use_container_width=True)

# Quick topic buttons
st.markdown("**Quick topics:**")
quick_cols = st.columns(5)
quick_topics = [
    "Quantum Computing",
    "Generative AI 2025",
    "Edge AI & IoT",
    "CRISPR Gene Editing",
    "Neuromorphic Computing",
]
for col, qt in zip(quick_cols, quick_topics):
    if col.button(qt, use_container_width=True, key=f"qt_{qt}"):
        topic = qt
        run = True

st.markdown("---")

# ── Research Execution ────────────────────────────────────────
if run and topic:

    # Check API key
    if not os.getenv("GROQ_API_KEY", "").strip():
        st.error("❌ No API key! Add your GROQ_API_KEY in the sidebar.")
        st.stop()

    # Status log
    status_area = st.empty()
    logs = []

    def update_status(msg: str, kind: str = "searching"):
        logs.append((msg, kind))
        html = ""
        for m, k in logs[-6:]:
            html += f'<div class="status-box {k}">{m}</div>'
        status_area.markdown(html, unsafe_allow_html=True)

    try:
        start = time.time()

        update_status("🤖 Initialising AI agents...", "searching")
        llm = get_llm()

        update_status(f'📡 Starting research on: "{topic}"', "searching")
        raw_data = do_research(topic, progress_callback=lambda m: update_status(m, "searching"))

        update_status("✍️  Synthesising report with LLM...", "writing")
        report = generate_report(topic, raw_data, llm)

        update_status("💾 Saving to knowledge repository...", "writing")
        filepath = save_report(topic, report)

        elapsed = time.time() - start
        update_status(f"✅ Done in {elapsed:.1f}s — saved to {filepath}", "done")

        # Display report
        st.markdown("---")
        st.markdown(
            f'<div class="report-container">{report}</div>',
            unsafe_allow_html=True
        )

        # Download button
        st.download_button(
            label="⬇️ Download Report (.md)",
            data=report,
            file_name=os.path.basename(filepath),
            mime="text/markdown",
        )

    except ValueError as e:
        update_status(f"❌ {e}", "error")
    except Exception as e:
        update_status(f"❌ Error: {e}", "error")
        st.exception(e)

elif run and not topic:
    st.warning("⚠️ Please enter a research topic first.")
