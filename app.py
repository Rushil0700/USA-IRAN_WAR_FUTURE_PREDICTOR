import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import streamlit as st

st.set_page_config(
    page_title="CRISIS·INTEL — War Analysis Engine",
    page_icon="🛰️",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500;600&family=IBM+Plex+Sans:wght@300;400;500;600&display=swap');

html, body, [class*="css"] {
    font-family: 'IBM Plex Sans', sans-serif !important;
    background-color: #0a0c0f !important;
    color: #c8d4e0 !important;
}
.stApp { background-color: #0a0c0f; }

section[data-testid="stSidebar"] {
    background-color: #111318 !important;
    border-right: 1px solid #1e2530 !important;
}
section[data-testid="stSidebar"] * { color: #c8d4e0 !important; }

[data-testid="metric-container"] {
    background: #111318;
    border: 1px solid #1e2530;
    border-radius: 4px;
    padding: 12px 14px;
}
[data-testid="stMetricValue"] {
    font-family: 'IBM Plex Mono', monospace !important;
    color: #ff6b6b !important;
    font-size: 24px !important;
}
[data-testid="stMetricLabel"] {
    font-family: 'IBM Plex Mono', monospace !important;
    font-size: 11px !important;
    color: #7a8fa0 !important;
    text-transform: uppercase;
    letter-spacing: 0.08em;
}

h1, h2, h3, h4 { color: #c8d4e0 !important; }

.stButton > button {
    background: transparent !important;
    border: 1px solid #2a3340 !important;
    color: #c8d4e0 !important;
    font-family: 'IBM Plex Mono', monospace !important;
    font-size: 12px !important;
    border-radius: 3px !important;
    transition: all .15s;
}
.stButton > button:hover {
    border-color: #e05555 !important;
    color: #ff6b6b !important;
    background: rgba(224,85,85,0.06) !important;
}

.stTextArea textarea, .stTextInput input {
    background: #111318 !important;
    border: 1px solid #1e2530 !important;
    color: #c8d4e0 !important;
    font-family: 'IBM Plex Mono', monospace !important;
    border-radius: 4px !important;
}
.stTextArea textarea:focus, .stTextInput input:focus {
    border-color: #4a9eff !important;
    box-shadow: none !important;
}

.stSelectbox > div > div {
    background: #111318 !important;
    border: 1px solid #1e2530 !important;
    color: #c8d4e0 !important;
    font-family: 'IBM Plex Mono', monospace !important;
}

.stSlider > div > div > div { background: #e05555 !important; }

hr { border-color: #1e2530 !important; }

.stTabs [data-baseweb="tab-list"] {
    background: #111318;
    border-bottom: 1px solid #1e2530;
    gap: 0;
}
.stTabs [data-baseweb="tab"] {
    font-family: 'IBM Plex Mono', monospace !important;
    font-size: 11px !important;
    letter-spacing: 0.06em;
    color: #7a8fa0 !important;
    padding: 8px 16px !important;
}
.stTabs [aria-selected="true"] {
    color: #ff6b6b !important;
    border-bottom: 2px solid #e05555 !important;
    background: transparent !important;
}

[data-testid="stExpander"] {
    background: #111318 !important;
    border: 1px solid #1e2530 !important;
    border-radius: 4px !important;
}
.streamlit-expanderHeader {
    background: #111318 !important;
    color: #c8d4e0 !important;
    font-family: 'IBM Plex Mono', monospace !important;
}

.stSpinner > div { border-top-color: #e05555 !important; }
.stAlert { background: #111318 !important; border: 1px solid #2a3340 !important; }

[data-testid="stPlotlyChart"] {
    background: transparent !important;
    border-radius: 4px;
}

@keyframes pulse {
    0%, 100% { opacity: 1; }
    50%       { opacity: 0.35; }
}
.live-dot {
    display: inline-block;
    width: 7px; height: 7px;
    background: #ff6b6b;
    border-radius: 50%;
    animation: pulse 1.5s infinite;
    margin-right: 6px;
    vertical-align: middle;
}

/* Hide default streamlit elements */
#MainMenu { visibility: hidden; }
footer    { visibility: hidden; }
header    { visibility: hidden; }
</style>
""", unsafe_allow_html=True)


# ── Load ML model once, cache for entire session ─────────────────────────────
@st.cache_resource(show_spinner="Training 3-model ensemble on 267 historical conflicts...")
def load_model():
    from models.conflict_model import ConflictPredictor
    return ConflictPredictor()

predictor = load_model()


# ── Sidebar ──────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style='padding: 4px 0 16px;'>
        <div style='font-family:"IBM Plex Mono",monospace;font-size:17px;
        font-weight:600;color:#ff6b6b;letter-spacing:0.08em;margin-bottom:2px;'>
        CRISIS·INTEL</div>
        <div style='font-size:10px;color:#3d4f60;font-family:"IBM Plex Mono",monospace;
        letter-spacing:0.06em;margin-bottom:8px;'>
        GEOPOLITICAL ML ENGINE v2.0</div>
        <div style='font-size:11px;color:#3d4f60;font-family:"IBM Plex Mono",monospace;'>
        <span class='live-dot'></span>LIVE · 2026 IRAN–ISRAEL–USA
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("---")

    # Navigation
    st.markdown("""
    <div style='font-family:"IBM Plex Mono",monospace;font-size:10px;color:#3d4f60;
    text-transform:uppercase;letter-spacing:0.1em;margin-bottom:8px;'>
    NAVIGATION</div>
    """, unsafe_allow_html=True)

    PAGES = {
        "🛰️  SITREP":     "sitrep",
        "📡  TIMELINE":   "timeline",
        "🧠  ANALYST":    "analyst",
        "⚡  WARCRAFT":   "warcraft",
        "📊  STRATMAP":   "stratmap",
        "🌐  ACTORS":     "actors",
    }

    if "page" not in st.session_state:
        st.session_state.page = "sitrep"

    for label, key in PAGES.items():
        active = st.session_state.page == key
        if st.button(
            label,
            key=f"nav_{key}",
            use_container_width=True,
            type="primary" if active else "secondary"
        ):
            st.session_state.page = key
            st.rerun()

    st.markdown("---")

    # ML Engine status
    stats = predictor.get_model_stats()
    st.markdown(f"""
    <div style='font-size:10px;color:#3d4f60;font-family:"IBM Plex Mono",monospace;
    line-height:2.0;'>
        ML ENGINE STATUS<br>
        <span style='color:#4caf7d;'>● ONLINE — 3 MODELS LOADED</span><br><br>
        RANDOM FOREST<br>
        <span style='color:#4a9eff;'>{stats['rf_accuracy_mean']}% ± {stats['rf_accuracy_std']}%</span><br><br>
        GRADIENT BOOST<br>
        <span style='color:#4a9eff;'>{stats['gb_accuracy_mean']}% ± {stats['gb_accuracy_std']}%</span><br><br>
        XGBOOST<br>
        <span style='color:#4a9eff;'>{stats['xgb_accuracy_mean']}% ± {stats['xgb_accuracy_std']}%</span><br><br>
        ENSEMBLE<br>
        <span style='color:#4caf7d;'>
        ~{round(stats['rf_accuracy_mean']*0.35 + stats['gb_accuracy_mean']*0.25 + stats['xgb_accuracy_mean']*0.40, 1)}%</span><br><br>
        TRAINING DATA<br>
        <span style='color:#4a9eff;'>{stats['training_scenarios']} scenarios</span><br><br>
        FEATURES<br>
        <span style='color:#4a9eff;'>{stats['features']} conflict features</span>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("---")

    st.markdown("""
    <div style='font-size:10px;color:#3d4f60;font-family:"IBM Plex Mono",monospace;
    line-height:1.8;'>
        SOURCES<br>
        ACLED · CENTCOM · Reuters<br>
        Al Jazeera · BBC · ISW<br>
        Atlantic Council · RAND<br><br>
        NEWS REFRESH: 60s TTL<br>
        MODEL: RF + GB + XGBoost<br>
        ENSEMBLE: 35/25/40 blend
    </div>
    """, unsafe_allow_html=True)


# ── Page routing ─────────────────────────────────────────────────────────────
page = st.session_state.page

if page == "sitrep":
    from pages.sitrep import render
    render(predictor)

elif page == "timeline":
    from pages.timeline import render
    render()

elif page == "analyst":
    from pages.analyst import render
    render(predictor)

elif page == "warcraft":
    from pages.warcraft import render
    render(predictor)

elif page == "stratmap":
    from pages.stratmap import render
    render(predictor)

elif page == "actors":
    from pages.actors import render
    render()