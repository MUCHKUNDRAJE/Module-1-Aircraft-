import os
import warnings

# Suppress deprecation warnings in Streamlit & underlying libraries
warnings.filterwarnings("ignore")

import streamlit as st
from pdf_tools import (
    search_manuals,
    list_ingested_manuals,
    ingest_pdf_to_vector_db,
    MANUAL_REGISTRY,
    VECTOR_DB_DIR,
)

# ---------------------------------------------------------------------------
# Page Configuration & Premium Dark Mode Setup
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="Technical Manuals Search & Score Inspector",
    page_icon="✈️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Ultra-Decent Dark Theme CSS
st.markdown(
    """
    <style>
    /* Global Dark Theme */
    .stApp {
        background-color: #090d16;
        color: #f1f5f9;
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
    }
    
    /* Header Card - Sleek Dark Gradient */
    .header-card {
        background: linear-gradient(135deg, #111827 0%, #0b0f19 100%);
        padding: 26px 36px;
        border-radius: 16px;
        border: 1px solid #1e293b;
        box-shadow: 0 12px 30px -10px rgba(0, 0, 0, 0.6);
        margin-bottom: 24px;
    }
    
    .header-title {
        font-size: 2.2rem;
        font-weight: 800;
        background: linear-gradient(90deg, #38bdf8 0%, #818cf8 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin: 0;
    }

    .header-subtitle {
        color: #94a3b8;
        font-size: 1.05rem;
        margin-top: 6px;
    }

    /* Workflow Step Badges */
    .step-badge {
        display: inline-block;
        background-color: #151d2a;
        color: #38bdf8;
        border: 1px solid #1e293b;
        border-radius: 20px;
        padding: 5px 14px;
        font-size: 0.85rem;
        font-weight: 600;
        margin-right: 8px;
    }

    /* Chunk Result Card - Dark Mode */
    .chunk-card {
        background-color: #111726;
        border: 1px solid #1e2a3e;
        border-radius: 14px;
        padding: 22px;
        margin-bottom: 18px;
        box-shadow: 0 4px 14px rgba(0, 0, 0, 0.3);
        transition: border-color 0.2s ease, box-shadow 0.2s ease;
    }
    
    .chunk-card:hover {
        border-color: #38bdf8;
        box-shadow: 0 6px 20px rgba(56, 189, 248, 0.12);
    }

    /* Score Badges - Dark Mode Glow */
    .badge-score-high {
        background-color: rgba(16, 185, 129, 0.14);
        color: #34d399;
        border: 1px solid rgba(16, 185, 129, 0.35);
        padding: 4px 12px;
        border-radius: 8px;
        font-weight: 700;
        font-size: 0.88rem;
    }

    .badge-score-med {
        background-color: rgba(245, 158, 11, 0.14);
        color: #fbbf24;
        border: 1px solid rgba(245, 158, 11, 0.35);
        padding: 4px 12px;
        border-radius: 8px;
        font-weight: 700;
        font-size: 0.88rem;
    }

    .badge-score-low {
        background-color: rgba(239, 68, 68, 0.14);
        color: #f87171;
        border: 1px solid rgba(239, 68, 68, 0.35);
        padding: 4px 12px;
        border-radius: 8px;
        font-weight: 700;
        font-size: 0.88rem;
    }

    .meta-tag {
        background-color: #182234;
        color: #cbd5e1;
        border: 1px solid #233149;
        padding: 4px 11px;
        border-radius: 6px;
        font-size: 0.83rem;
        margin-right: 8px;
        font-weight: 500;
    }

    .chunk-text {
        background-color: #090e18;
        border-left: 4px solid #38bdf8;
        padding: 16px 20px;
        border-radius: 0 10px 10px 0;
        font-family: 'SFMono-Regular', Consolas, 'Liberation Mono', Menlo, monospace;
        font-size: 0.92rem;
        line-height: 1.65;
        white-space: pre-wrap;
        color: #e2e8f0;
        margin-top: 12px;
        border-top: 1px solid #162032;
        border-right: 1px solid #162032;
        border-bottom: 1px solid #162032;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# Sidebar: Registered Manuals & Collections
# ---------------------------------------------------------------------------
with st.sidebar:
    st.image("https://img.icons8.com/isometric-folders/100/airplane.png", width=56)
    st.title("Technical Manuals")
    st.markdown("---")
    
    st.subheader("📚 Registered Manuals")
    ingested_info = list_ingested_manuals.invoke({})
    
    for key, meta in MANUAL_REGISTRY.items():
        db_path = os.path.join(VECTOR_DB_DIR, key)
        is_ingested = os.path.exists(db_path) and len(os.listdir(db_path)) > 0
        
        status_icon = "🟢" if is_ingested else "🔴"
        st.markdown(f"**{status_icon} `{key}`**")
        st.caption(meta["description"][:90] + "...")
        
        if not is_ingested:
            if st.button(f"⚡ Ingest {meta['file']}", key=f"ingest_{key}"):
                with st.spinner(f"Ingesting {meta['file']}..."):
                    res = ingest_pdf_to_vector_db.invoke({"pdf_filename": meta["file"]})
                    st.success(res)
                    st.rerun()
        st.markdown("---")
        
    st.subheader("📊 Ingested Collections")
    st.code(ingested_info, language="text")

# ---------------------------------------------------------------------------
# Header Section (Dark Theme)
# ---------------------------------------------------------------------------
st.markdown(
    """
    <div class="header-card">
        <h1 class="header-title">✈️ Technical Manuals Chunk Search & Score Inspector</h1>
        <div class="header-subtitle">Search technical manuals, pick a document, and inspect matched chunks with vector scores.</div>
        <div style="margin-top: 16px;">
            <span class="step-badge">1. Input Query</span> ➔ 
            <span class="step-badge">2. Search Manuals</span> ➔ 
            <span class="step-badge">3. Pick a Manual</span> ➔ 
            <span class="step-badge">4. Gives Chunks with Scores</span>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# STEP 1: Input Query
# ---------------------------------------------------------------------------
st.markdown("### 🔍 Step 1: Input Query")

col_search, col_k = st.columns([4, 1])

with col_search:
    query_input = st.text_input(
        "Enter technical maintenance query:",
        placeholder="e.g., How to inspect engine oil pressure or troubleshoot turbine vibration?",
        key="query_input",
    )

with col_k:
    top_k = st.slider("Chunks (per manual)", min_value=1, max_value=10, value=5, step=1)

# Helper function to invoke st.button without deprecation warnings
def render_full_button(label: str, type_val: str = "primary") -> bool:
    try:
        return st.button(label, type=type_val, use_container_width=True)
    except TypeError:
        return st.button(label, type=type_val)

search_triggered = render_full_button("🚀 Search All Manuals")

# Helper function to compute similarity percentage
def calc_similarity_pct(distance_score: float) -> float:
    sim = max(0.0, (1.0 - (distance_score / 2.0))) * 100.0
    return round(sim, 1)

# Helper function for score badges in dark mode
def get_score_badge(sim_pct: float, distance_score: float):
    if sim_pct >= 75.0 or distance_score <= 0.4:
        return f'<span class="badge-score-high">High Match ({sim_pct}%)</span>'
    elif sim_pct >= 55.0 or distance_score <= 0.7:
        return f'<span class="badge-score-med">Medium Match ({sim_pct}%)</span>'
    else:
        return f'<span class="badge-score-low">Low Match ({sim_pct}%)</span>'

# ---------------------------------------------------------------------------
# STEP 2: Execute Search & Log Chunks to Terminal
# ---------------------------------------------------------------------------
if search_triggered or query_input.strip():
    if not query_input.strip():
        st.warning("Please enter a query to search manuals.")
    else:
        with st.spinner("Searching manual vector databases..."):
            print(f"\n=======================================================")
            print(f"[STREAMLIT SEARCH INITIATED] Query: '{query_input.strip()}' (top_k={top_k})")
            print(f"=======================================================\n")
            
            all_results = {}
            total_matches_found = 0
            
            for manual_key in MANUAL_REGISTRY.keys():
                raw_res = search_manuals.invoke({
                    "query": query_input.strip(),
                    "manual_key": manual_key,
                    "return_json": True
                })
                
                if isinstance(raw_res, dict) and "results" in raw_res:
                    chunks = raw_res["results"][:top_k]
                    if chunks:
                        all_results[manual_key] = {
                            "description": MANUAL_REGISTRY[manual_key]["description"],
                            "chunks": chunks,
                            "top_score": chunks[0]["score"] if chunks else 999.0,
                            "count": len(chunks)
                        }
                        total_matches_found += len(chunks)
            
            st.session_state["search_results"] = all_results
            st.session_state["active_query"] = query_input.strip()

# Render Search Results if available
if "search_results" in st.session_state and st.session_state["search_results"]:
    results = st.session_state["search_results"]
    active_query = st.session_state.get("active_query", "")
    
    st.markdown("---")
    
    # -----------------------------------------------------------------------
    # STEP 3: Pick a Manual
    # -----------------------------------------------------------------------
    st.markdown("### 📖 Step 2 & 3: Pick a Manual")
    
    # Summary Metrics Row
    m_col1, m_col2, m_col3 = st.columns(3)
    with m_col1:
        st.metric("Manuals Matched", len(results))
    with m_col2:
        total_chunks = sum(r["count"] for r in results.values())
        st.metric("Total Chunks Found", total_chunks)
    with m_col3:
        best_manual = min(results.items(), key=lambda x: x[1]["top_score"])
        best_pct = calc_similarity_pct(best_manual[1]["top_score"])
        st.metric("Top Match Similarity", f"{best_pct}%", help=f"Best match in {best_manual[0]}")

    st.markdown("Click on a tab below to pick a manual and inspect its matching chunks:")
    
    manual_keys = list(results.keys())
    
    tab_titles = [
        f"📘 {m_key} ({results[m_key]['count']} chunks)"
        for m_key in manual_keys
    ]
    
    tabs = st.tabs(tab_titles)
    
    # -----------------------------------------------------------------------
    # STEP 4: Gives Chunks with Scores
    # -----------------------------------------------------------------------
    for idx, tab in enumerate(tabs):
        m_key = manual_keys[idx]
        m_data = results[m_key]
        
        with tab:
            st.markdown(f"#### 📘 Selected Manual: `{m_key}`")
            st.caption(f"**Description:** {m_data['description']}")
            st.markdown(f"Showing **{m_data['count']}** chunks for query: *'{active_query}'*")
            st.markdown("---")
            
            for chunk_idx, chunk in enumerate(m_data["chunks"]):
                raw_dist = chunk["score"]
                sim_pct = calc_similarity_pct(raw_dist)
                badge_html = get_score_badge(sim_pct, raw_dist)
                
                # Chunk Card Container (Dark Mode)
                st.markdown(
                    f"""
                    <div class="chunk-card">
                        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 10px;">
                            <div>
                                <span class="meta-tag" style="background-color: #0284c7; color: #ffffff; font-weight: 700; border: none;">Chunk #{chunk['match']}</span>
                                <span class="meta-tag">📄 Source: {chunk['source']}</span>
                                <span class="meta-tag">📍 Page {chunk['page']}</span>
                            </div>
                            <div>
                                {badge_html}
                            </div>
                        </div>
                        <div style="display: flex; gap: 16px; margin: 8px 0; font-size: 0.88rem; color: #94a3b8;">
                            <span><strong>Chroma Distance Score:</strong> <code>{raw_dist:.4f}</code> (Lower is closer)</span>
                            <span>|</span>
                            <span><strong>Relevance Score:</strong> <code>{sim_pct}%</code></span>
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
                
                st.progress(int(sim_pct) / 100.0)
                
                with st.expander(f"📄 View Chunk #{chunk['match']} Text Content", expanded=(chunk_idx == 0)):
                    st.markdown(f'<div class="chunk-text">{chunk["content"]}</div>', unsafe_allow_html=True)
                    
                    if chunk.get("images"):
                        st.markdown("**Associated Images:**")
                        img_cols = st.columns(min(len(chunk["images"]), 3))
                        for img_i, img_info in enumerate(chunk["images"]):
                            with img_cols[img_i % 3]:
                                img_path = img_info.get("path")
                                if img_path and os.path.exists(img_path):
                                    try:
                                        st.image(img_path, caption=img_info["name"])
                                    except Exception:
                                        st.caption(f"🖼️ {img_info['name']}")
                                else:
                                    st.caption(f"🖼️ {img_info['name']}")

                st.markdown("<div style='height: 12px;'></div>", unsafe_allow_html=True)

elif search_triggered:
    st.info("No matching chunks found for your search query in any ingested manual collection.")
else:
    st.info("💡 **Ready to Search:** Type your query above and click **'🚀 Search All Manuals'** to view matched chunks and vector distance scores.")
