import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import streamlit as st
import plotly.graph_objects as go
from data.training_data import OUTCOME_LABELS, OUTCOME_COLORS
from models.conflict_model import CURRENT_WAR_FEATURES

def render(predictor):
    st.markdown("""
    <div style='margin-bottom:20px;'>
        <div style='font-family:"IBM Plex Mono",monospace;font-size:10px;color:#3d4f60;
        text-transform:uppercase;letter-spacing:0.12em;margin-bottom:6px;'>
        MODULE 03 · ML ANALYSIS ENGINE</div>
        <h1 style='font-size:26px;font-weight:600;color:#c8d4e0;margin:0;'>
        ANALYST — Deep ML Analysis</h1>
        <p style='color:#7a8fa0;font-size:13px;margin-top:6px;'>
        Adjust conflict parameters manually · See how each feature shifts the
        prediction · Compare RF vs GB vs XGBoost live
        </p>
    </div>""", unsafe_allow_html=True)

    st.markdown("""<div style='font-family:"IBM Plex Mono",monospace;font-size:10px;
    color:#3d4f60;text-transform:uppercase;letter-spacing:0.1em;margin-bottom:12px;'>
    MANUAL FEATURE ADJUSTMENT — DRAG SLIDERS TO RE-RUN MODEL</div>""",
    unsafe_allow_html=True)

    # ── Sliders ───────────────────────────────────────────────────────────
    col1, col2 = st.columns(2)

    with col1:
        days     = st.slider("Days Active",               0,   365, CURRENT_WAR_FEATURES["days_active"])
        missiles = st.slider("Missiles Fired",             0,  1000, CURRENT_WAR_FEATURES["missiles_fired"])
        cas      = st.slider("Casualties (thousands)",   0.0,  50.0, float(CURRENT_WAR_FEATURES["casualties_total"]), 0.1)
        oil      = st.slider("Oil Price Spike %",          0,   150, CURRENT_WAR_FEATURES["oil_price_spike"])
        nuclear  = st.slider("Nuclear Risk (0-4)",         0,     4, CURRENT_WAR_FEATURES["nuclear_risk"])
        strait   = st.slider("Strait Blocked (0/1)",       0,     1, CURRENT_WAR_FEATURES["strait_blocked"])
        us_inv   = st.slider("US Involved (0/1)",          0,     1, CURRENT_WAR_FEATURES["us_involved"])
        proxy    = st.slider("Proxy Active (0/1)",         0,     1, CURRENT_WAR_FEATURES["proxy_active"])
        regime   = st.slider("Regime Change Risk (0-3)",   0,     3, CURRENT_WAR_FEATURES["regime_change_risk"])

    with col2:
        econ     = st.slider("Economic Pressure (0-3)",    0,     3, CURRENT_WAR_FEATURES["economic_pressure"])
        unity    = st.slider("International Unity (0-3)",  0,     3, CURRENT_WAR_FEATURES["international_unity"])
        milbal   = st.slider("Military Balance (-2 to 2)", -2,    2, CURRENT_WAR_FEATURES["military_balance"])
        durcap   = st.slider("War Duration Cap (0-3)",     0,     3, CURRENT_WAR_FEATURES["war_duration_cap"])
        dompress = st.slider("Domestic Pressure (0-3)",    0,     3, CURRENT_WAR_FEATURES["domestic_pressure"])
        cf_talks = st.slider("Ceasefire Talks (0/1)",      0,     1, CURRENT_WAR_FEATURES["ceasefire_talks_active"])
        depletion= st.slider("Missile Depletion (0-3)",    0,     3, CURRENT_WAR_FEATURES["missile_depletion_rate"])
        leader_k = st.slider("Leader Killed (0/1)",        0,     1, CURRENT_WAR_FEATURES["leader_killed"])
        econ_col = st.slider("Economic Collapse (0-3)",    0,     3, CURRENT_WAR_FEATURES["economic_collapse_score"])

    custom = {
        "days_active":             days,
        "missiles_fired":          missiles,
        "casualties_total":        cas,
        "oil_price_spike":         oil,
        "strait_blocked":          strait,
        "nuclear_risk":            nuclear,
        "us_involved":             us_inv,
        "proxy_active":            proxy,
        "regime_change_risk":      regime,
        "economic_pressure":       econ,
        "international_unity":     unity,
        "military_balance":        milbal,
        "war_duration_cap":        durcap,
        "domestic_pressure":       dompress,
        "ceasefire_talks_active":  cf_talks,
        "missile_depletion_rate":  depletion,
        "leader_killed":           leader_k,
        "economic_collapse_score": econ_col,
    }

    result    = predictor.predict_scenario(custom)
    esc       = predictor.predict_escalation_index(custom)
    pred_color = result["predicted_color"]
    esc_color  = "#ff6b6b" if esc >= 70 else "#ffc96b" if esc >= 45 else "#4caf7d"

    st.markdown("---")

    # ── Build prob bars as separate string to avoid nested f-string issues ──
    prob_html = ""
    for i in range(5):
        p     = result["probabilities"].get(i, 0) * 100
        c     = OUTCOME_COLORS[i]
        lbl   = OUTCOME_LABELS[i]
        w     = f"{p:.0f}"
        pstr  = f"{p:.1f}%"
        prob_html += (
            f'<div style="display:flex;align-items:center;gap:8px;margin-bottom:4px;">'
            f'<div style="font-size:11px;color:#7a8fa0;width:175px;">{lbl}</div>'
            f'<div style="flex:1;height:5px;background:#1e2530;border-radius:3px;">'
            f'<div style="height:5px;width:{w}%;background:{c};border-radius:3px;"></div>'
            f'</div>'
            f'<div style="font-family:IBM Plex Mono,monospace;font-size:11px;'
            f'color:{c};width:42px;text-align:right;">{pstr}</div>'
            f'</div>'
        )

    conf_str   = f"{result['confidence']*100:.1f}%"
    esc_str    = f"{esc}/100"
    pred_label = result["predicted_label"]

    st.markdown(
        f"<div style='background:#111318;border:1px solid {pred_color}55;"
        f"border-left:4px solid {pred_color};border-radius:4px;"
        f"padding:16px 20px;margin-bottom:16px;'>"
        f"<div style='display:flex;gap:24px;align-items:center;flex-wrap:wrap;'>"
        f"<div>"
        f"<div style='font-family:IBM Plex Mono,monospace;font-size:10px;"
        f"color:#3d4f60;text-transform:uppercase;margin-bottom:4px;'>"
        f"LIVE PREDICTION (updates with sliders)</div>"
        f"<div style='font-size:22px;font-weight:600;color:{pred_color};'>"
        f"{pred_label}</div>"
        f"<div style='font-size:11px;color:#7a8fa0;font-family:IBM Plex Mono,monospace;'>"
        f"Confidence: {conf_str}</div>"
        f"</div>"
        f"<div>"
        f"<div style='font-family:IBM Plex Mono,monospace;font-size:10px;"
        f"color:#3d4f60;margin-bottom:4px;'>ESCALATION INDEX</div>"
        f"<div style='font-family:IBM Plex Mono,monospace;font-size:38px;"
        f"font-weight:600;color:{esc_color};'>{esc_str}</div>"
        f"</div>"
        f"<div style='flex:1;min-width:200px;'>"
        f"<div style='font-family:IBM Plex Mono,monospace;font-size:10px;"
        f"color:#3d4f60;margin-bottom:6px;'>ALL SCENARIO PROBABILITIES</div>"
        f"{prob_html}"
        f"</div>"
        f"</div>"
        f"</div>",
        unsafe_allow_html=True
    )

    # ── Model comparison bar chart ────────────────────────────────────────
    st.markdown("""<div style='font-family:"IBM Plex Mono",monospace;font-size:10px;
    color:#3d4f60;text-transform:uppercase;letter-spacing:0.1em;margin-bottom:10px;'>
    MODEL COMPARISON — RF vs GB vs XGBOOST</div>""", unsafe_allow_html=True)

    models_data = [
        ("Random Forest",  result["rf_probs"],  "#4a9eff"),
        ("Gradient Boost", result["gb_probs"],  "#9b7fe8"),
        ("XGBoost",        result["xgb_probs"], "#4caf7d"),
    ]

    fig = go.Figure()
    for name, model_probs, bar_color in models_data:
        fig.add_trace(go.Bar(
            name=name,
            x=[OUTCOME_LABELS[i] for i in range(5)],
            y=[model_probs.get(i, 0) * 100 for i in range(5)],
            marker_color=bar_color,
            opacity=0.85,
        ))

    fig.update_layout(
        barmode="group",
        paper_bgcolor="#0a0c0f",
        plot_bgcolor="#111318",
        height=320,
        margin=dict(l=10, r=10, t=10, b=60),
        font=dict(family="IBM Plex Mono", color="#7a8fa0", size=11),
        xaxis=dict(gridcolor="#1e2530", linecolor="#1e2530"),
        yaxis=dict(gridcolor="#1e2530", linecolor="#1e2530",
                   ticksuffix="%", range=[0, 100]),
        legend=dict(
            font=dict(family="IBM Plex Mono", size=11, color="#7a8fa0"),
            bgcolor="rgba(0,0,0,0)"
        ),
    )
    st.plotly_chart(fig, use_container_width=True)

    # ── 90-day timeline ───────────────────────────────────────────────────
    st.markdown("""<div style='font-family:"IBM Plex Mono",monospace;font-size:10px;
    color:#3d4f60;text-transform:uppercase;letter-spacing:0.1em;margin-bottom:10px;'>
    90-DAY ESCALATION TRAJECTORY FROM CURRENT SLIDER STATE</div>""",
    unsafe_allow_html=True)

    timeline = predictor.predict_timeline(custom)
    fig2 = go.Figure()
    fig2.add_trace(go.Scatter(
        x=[f"Day +{t['day']}" for t in timeline],
        y=[t["escalation"] for t in timeline],
        mode="lines+markers",
        line=dict(color="#ffc96b", width=2),
        marker=dict(
            color=[t["predicted_color"] for t in timeline],
            size=10,
            line=dict(color="#0a0c0f", width=1)
        ),
        text=[t["predicted_label"] for t in timeline],
        hovertemplate="<b>Day +%{x}</b><br>Escalation: %{y}/100<br>%{text}<extra></extra>",
        fill="tozeroy",
        fillcolor="rgba(232,169,74,0.06)",
    ))
    fig2.update_layout(
        paper_bgcolor="#0a0c0f",
        plot_bgcolor="#111318",
        height=280,
        margin=dict(l=10, r=10, t=10, b=40),
        font=dict(family="IBM Plex Mono", color="#7a8fa0", size=11),
        xaxis=dict(gridcolor="#1e2530", linecolor="#1e2530"),
        yaxis=dict(gridcolor="#1e2530", linecolor="#1e2530",
                   range=[0, 100], title="Escalation Index"),
    )
    st.plotly_chart(fig2, use_container_width=True)

    st.markdown("""<div style='font-size:11px;color:#3d4f60;
    font-family:"IBM Plex Mono",monospace;'>
    ● Marker color = predicted scenario at that point.
    Trajectory simulates missile depletion, economic pressure,
    and ceasefire talk probability after Day 45.</div>""",
    unsafe_allow_html=True)