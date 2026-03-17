import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import streamlit as st
import plotly.graph_objects as go
from datetime import datetime, timezone
import feedparser
from data.training_data import OUTCOME_LABELS, OUTCOME_COLORS
from models.conflict_model import CURRENT_WAR_FEATURES

WAR_START = datetime(2026, 2, 28, tzinfo=timezone.utc)

STATS = {
    "days_active"  : (datetime.now(timezone.utc) - WAR_START).days + 1,
    "total_dead"   : "2,300+",
    "iranian_dead" : "4,400+",
    "us_dead"      : 13,
    "missiles"     : "700+",
    "drones"       : "3,600+",
    "targets"      : "5,000+",
    "oil"          : 105,
    "oil_chg"      : 24,
    "strait"       : "BLOCKED",
}

RISK_VECTORS = [
    ("Strait of Hormuz",        "Blocked",           "CRITICAL", "#ff4444"),
    ("Nuclear Escalation",      "Monitoring",        "CRITICAL", "#ff4444"),
    ("Lebanon Ground War",      "Active — Day 1",    "HIGH",     "#ffc96b"),
    ("US Troop Casualties",     "13 KIA",            "HIGH",     "#ffc96b"),
    ("Gulf State Stability",    "Fragile",           "HIGH",     "#ffc96b"),
    ("Iran Regime Stability",   "Transitional",      "HIGH",     "#ffc96b"),
    ("Israeli Interceptors",    "Critically Low",    "HIGH",     "#ffc96b"),
    ("Cyber Warfare",           "Elevated",          "MEDIUM",   "#4a9eff"),
    ("Ceasefire Diplomacy",     "Distant",           "MEDIUM",   "#4a9eff"),
    ("Houthi Re-entry",         "Dormant",           "LOW",      "#4caf7d"),
]

@st.cache_data(ttl=60)
def fetch_news():
    keywords = [
        "iran","israel","irgc","hezbollah","hormuz","tehran",
        "netanyahu","trump","nuclear","missile","airstrike",
        "middle east","persian gulf","khamenei","strait"
    ]
    feeds = [
        ("Reuters", "https://feeds.reuters.com/Reuters/worldNews"),
        ("Al Jazeera", "https://www.aljazeera.com/xml/rss/all.xml"),
        ("BBC", "http://feeds.bbci.co.uk/news/world/rss.xml"),
    ]
    articles = []
    for source, url in feeds:
        try:
            feed = feedparser.parse(url)
            for entry in feed.entries[:15]:
                title   = entry.get("title","")
                summary = entry.get("summary","")[:220]
                score   = sum(1 for k in keywords if k in (title+summary).lower())
                if score >= 1:
                    articles.append({
                        "source":    source,
                        "title":     title,
                        "summary":   summary,
                        "link":      entry.get("link","#"),
                        "published": entry.get("published","")[:16],
                        "score":     score,
                    })
        except Exception:
            continue
    return sorted(articles, key=lambda x: x["score"], reverse=True)[:10]

def stat_card(label, value, color="#ff6b6b", sub=""):
    st.markdown(f"""
    <div style='background:#111318;border:1px solid #1e2530;border-radius:4px;padding:14px;'>
        <div style='font-family:"IBM Plex Mono",monospace;font-size:10px;color:#3d4f60;
        text-transform:uppercase;letter-spacing:0.08em;margin-bottom:6px;'>{label}</div>
        <div style='font-family:"IBM Plex Mono",monospace;font-size:22px;
        font-weight:600;color:{color};'>{value}</div>
        {f'<div style="font-size:10px;color:#3d4f60;font-family:IBM Plex Mono,monospace;margin-top:3px;">{sub}</div>' if sub else ''}
    </div>""", unsafe_allow_html=True)

def render(predictor):
    # ── Header ───────────────────────────────────────────────────────────
    st.markdown("""
    <div style='margin-bottom:20px;'>
        <div style='font-family:"IBM Plex Mono",monospace;font-size:10px;color:#3d4f60;
        text-transform:uppercase;letter-spacing:0.12em;margin-bottom:6px;'>
        MODULE 01 · SITUATION REPORT</div>
        <h1 style='font-size:26px;font-weight:600;color:#c8d4e0;margin:0;'>
        SITREP — Live Intelligence + ML Prediction</h1>
        <p style='color:#7a8fa0;font-size:13px;margin-top:6px;'>
        Auto-refreshing RSS · 3-model ensemble · Escalation index · 18 conflict features
        </p>
    </div>""", unsafe_allow_html=True)

    # ── ML Prediction Banner ──────────────────────────────────────────────
    result = predictor.predict_scenario(CURRENT_WAR_FEATURES)
    esc    = predictor.predict_escalation_index(CURRENT_WAR_FEATURES)
    color  = result["predicted_color"]
    esc_color = "#ff6b6b" if esc >= 70 else "#ffc96b" if esc >= 45 else "#4caf7d"

    prob_bars = "".join([f"""
    <div style='display:flex;align-items:center;gap:8px;margin-bottom:4px;'>
        <div style='font-size:11px;color:#7a8fa0;width:190px;'>{OUTCOME_LABELS[i]}</div>
        <div style='flex:1;height:5px;background:#1e2530;border-radius:3px;'>
            <div style='height:5px;width:{result["probabilities"].get(i,0)*100:.0f}%;
            background:{OUTCOME_COLORS[i]};border-radius:3px;'></div>
        </div>
        <div style='font-family:"IBM Plex Mono",monospace;font-size:11px;
        color:{OUTCOME_COLORS[i]};width:44px;text-align:right;'>
        {result["probabilities"].get(i,0)*100:.1f}%</div>
    </div>""" for i in range(5)])

    st.markdown(f"""
    <div style='background:#111318;border:1px solid {color}55;border-left:4px solid {color};
    border-radius:4px;padding:18px 20px;margin-bottom:20px;'>
        <div style='display:flex;gap:28px;align-items:flex-start;flex-wrap:wrap;'>
            <div style='min-width:200px;'>
                <div style='font-family:"IBM Plex Mono",monospace;font-size:10px;
                color:#3d4f60;text-transform:uppercase;letter-spacing:0.1em;margin-bottom:6px;'>
                ML ENSEMBLE PREDICTION</div>
                <div style='font-size:20px;font-weight:600;color:{color};margin-bottom:4px;'>
                {result["predicted_label"]}</div>
                <div style='font-size:11px;color:#7a8fa0;font-family:"IBM Plex Mono",monospace;'>
                Confidence: {result["confidence"]*100:.1f}% · RF+GB+XGB</div>
                <div style='margin-top:10px;font-family:"IBM Plex Mono",monospace;
                font-size:10px;color:#3d4f60;'>MODEL AGREEMENT</div>
                <div style='font-size:11px;color:#7a8fa0;margin-top:3px;'>
                RF → {OUTCOME_LABELS[max(result["rf_probs"], key=result["rf_probs"].get)]}<br>
                GB → {OUTCOME_LABELS[max(result["gb_probs"], key=result["gb_probs"].get)]}<br>
                XGB → {OUTCOME_LABELS[max(result["xgb_probs"], key=result["xgb_probs"].get)]}
                </div>
            </div>
            <div style='flex:1;min-width:260px;'>
                <div style='font-family:"IBM Plex Mono",monospace;font-size:10px;
                color:#3d4f60;margin-bottom:8px;'>SCENARIO PROBABILITIES</div>
                {prob_bars}
            </div>
            <div style='text-align:center;min-width:100px;'>
                <div style='font-family:"IBM Plex Mono",monospace;font-size:10px;
                color:#3d4f60;margin-bottom:6px;'>ESCALATION</div>
                <div style='font-family:"IBM Plex Mono",monospace;font-size:42px;
                font-weight:600;color:{esc_color};line-height:1;'>
                {esc}<span style='font-size:16px;'>/100</span></div>
                <div style='height:6px;background:#1e2530;border-radius:3px;margin-top:8px;'>
                    <div style='height:6px;width:{esc}%;background:{esc_color};
                    border-radius:3px;'></div>
                </div>
                <div style='font-size:10px;color:#3d4f60;margin-top:4px;
                font-family:"IBM Plex Mono",monospace;'>
                {"CRITICAL" if esc>=70 else "HIGH" if esc>=45 else "ELEVATED"}
                </div>
            </div>
        </div>
    </div>""", unsafe_allow_html=True)

    # ── Stat Cards ────────────────────────────────────────────────────────
    c1,c2,c3,c4 = st.columns(4)
    with c1: stat_card("DAYS ACTIVE",       f"Day {STATS['days_active']}", "#ff6b6b", "Since Feb 28 2026")
    with c2: stat_card("TOTAL DEAD",        STATS["total_dead"],           "#ff6b6b", "All combatants")
    with c3: stat_card("OIL PRICE",         f"${STATS['oil']}/bbl",        "#ffc96b", f"+{STATS['oil_chg']}% since war")
    with c4: stat_card("STRAIT OF HORMUZ",  STATS["strait"],               "#ff6b6b", "Global chokepoint")

    st.markdown("<div style='margin-bottom:10px;'></div>", unsafe_allow_html=True)

    c5,c6,c7,c8 = st.columns(4)
    with c5: stat_card("IRAN MILITARY KIA", STATS["iranian_dead"], "#ff6b6b", "Est. IRGC + regular")
    with c6: stat_card("MISSILES FIRED",    STATS["missiles"],     "#ffc96b", f"+ {STATS['drones']} drones")
    with c7: stat_card("US TARGETS IN IRAN",STATS["targets"],      "#4a9eff", "CENTCOM confirmed")
    with c8: stat_card("US TROOPS KIA",     str(STATS["us_dead"]), "#ff6b6b", "Confirmed")

    # ── Feature Importance ────────────────────────────────────────────────
    st.markdown("<div style='margin:20px 0 10px;'></div>", unsafe_allow_html=True)
    st.markdown("""<div style='font-family:"IBM Plex Mono",monospace;font-size:10px;
    color:#3d4f60;text-transform:uppercase;letter-spacing:0.1em;margin-bottom:10px;
    padding-bottom:6px;border-bottom:1px solid #1e2530;'>
    ML FEATURE IMPORTANCE — WHAT DRIVES THE PREDICTION</div>""",
    unsafe_allow_html=True)

    feats  = predictor.get_top_features(8)
    names  = [f[0].replace("_"," ").upper() for f in feats]
    vals   = [round(f[1]*100, 1) for f in feats]
    colors = ["#ff6b6b","#ffc96b","#4a9eff","#9b7fe8",
              "#4caf7d","#ff6b6b","#ffc96b","#4a9eff"]

    fig = go.Figure(go.Bar(
        x=vals, y=names, orientation="h",
        marker_color=colors,
        text=[f"{v}%" for v in vals],
        textposition="outside",
        textfont=dict(family="IBM Plex Mono", size=11, color="#c8d4e0"),
    ))
    fig.update_layout(
        paper_bgcolor="#0a0c0f", plot_bgcolor="#111318",
        height=300, margin=dict(l=10,r=60,t=10,b=10),
        font=dict(family="IBM Plex Mono", color="#7a8fa0", size=11),
        xaxis=dict(gridcolor="#1e2530", ticksuffix="%",
                   range=[0, max(vals)+4], linecolor="#1e2530"),
        yaxis=dict(gridcolor="#1e2530", linecolor="#1e2530"),
        showlegend=False,
    )
    st.plotly_chart(fig, use_container_width=True)

    # ── Risk Matrix ───────────────────────────────────────────────────────
    st.markdown("""<div style='font-family:"IBM Plex Mono",monospace;font-size:10px;
    color:#3d4f60;text-transform:uppercase;letter-spacing:0.1em;margin-bottom:10px;
    padding-bottom:6px;border-bottom:1px solid #1e2530;'>
    THREAT VECTOR MATRIX</div>""", unsafe_allow_html=True)

    for vector, status, level, lcolor in RISK_VECTORS:
        st.markdown(f"""
        <div style='background:#111318;border:1px solid #1e2530;border-radius:4px;
        padding:9px 14px;margin-bottom:5px;display:flex;gap:12px;align-items:center;'>
            <div style='font-family:"IBM Plex Mono",monospace;font-size:10px;
            font-weight:600;color:{lcolor};min-width:70px;'>● {level}</div>
            <div style='min-width:180px;font-size:13px;font-weight:500;
            color:#c8d4e0;'>{vector}</div>
            <div style='font-size:12px;color:#7a8fa0;font-family:
            "IBM Plex Mono",monospace;'>{status}</div>
        </div>""", unsafe_allow_html=True)

    # ── Live News ─────────────────────────────────────────────────────────
    st.markdown("<div style='margin-top:20px;'></div>", unsafe_allow_html=True)
    st.markdown("""<div style='font-family:"IBM Plex Mono",monospace;font-size:10px;
    color:#3d4f60;text-transform:uppercase;letter-spacing:0.1em;margin-bottom:10px;
    padding-bottom:6px;border-bottom:1px solid #1e2530;'>
    📡 LIVE NEWS FEED — AUTO-REFRESHES EVERY 60s</div>""",
    unsafe_allow_html=True)

    with st.spinner("Fetching Reuters · Al Jazeera · BBC..."):
        articles = fetch_news()

    if articles:
        for a in articles[:6]:
            dots = "●" * min(a["score"], 5)
            st.markdown(f"""
            <div style='background:#111318;border:1px solid #1e2530;border-radius:4px;
            padding:10px 14px;margin-bottom:6px;'>
                <div style='display:flex;justify-content:space-between;margin-bottom:3px;'>
                    <span style='font-family:"IBM Plex Mono",monospace;font-size:10px;
                    color:#3d4f60;'>{a["source"]} · {a["published"]}</span>
                    <span style='font-family:"IBM Plex Mono",monospace;font-size:10px;
                    color:#e8a94a;'>{dots}</span>
                </div>
                <a href='{a["link"]}' target='_blank' style='font-size:13px;
                font-weight:500;color:#4a9eff;text-decoration:none;'>{a["title"]}</a>
                <div style='font-size:11px;color:#7a8fa0;margin-top:3px;
                line-height:1.5;'>{a["summary"]}</div>
            </div>""", unsafe_allow_html=True)
    else:
        st.markdown("""<div style='background:#111318;border:1px solid #1e2530;
        border-radius:4px;padding:14px;color:#7a8fa0;font-size:13px;'>
        ⚠ Live feed unavailable. Run with internet access for live news.</div>""",
        unsafe_allow_html=True)

    col1, col2 = st.columns([1,4])
    with col1:
        if st.button("🔄 REFRESH FEED", use_container_width=True):
            st.cache_data.clear()
            st.rerun()
    with col2:
        now = datetime.now(timezone.utc).strftime("%H:%M:%S UTC")
        st.markdown(f"""<div style='font-family:"IBM Plex Mono",monospace;
        font-size:11px;color:#3d4f60;padding-top:8px;'>
        Last updated: {now}</div>""", unsafe_allow_html=True)