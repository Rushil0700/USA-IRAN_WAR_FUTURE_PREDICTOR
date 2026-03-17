import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import streamlit as st
import plotly.graph_objects as go
import pandas as pd
from data.training_data import OUTCOME_LABELS, OUTCOME_COLORS
from models.conflict_model import CURRENT_WAR_FEATURES

OIL_DATA = pd.DataFrame({
    "day":   list(range(19)),
    "price": [84,89,94,96,98,99,100,100,101,101,102,102,103,103,104,104,104,105,105],
    "event": ["Pre-war","","","Gulf strikes","","","Day 6","","","","Day 11","",
              "","Larijani killed","","Isfahan struck","","Lebanon invasion","Today"],
})

CAS_DATA = pd.DataFrame({
    "day":      list(range(19)),
    "iran_mil": [0,200,500,900,1200,1500,1800,2100,2400,2700,3000,3200,
                 3500,3800,4000,4100,4200,4350,4400],
    "us_isr":   [0,5,12,20,25,28,30,33,35,37,40,41,42,44,45,46,47,48,58],
})

WILDCARDS = [
    ("< 2%",  "#ff4444", "Nuclear / Radiological Device Use",
     "Existential risk. Immediate NATO discussion, potential nuclear response."),
    ("~12%",  "#ff6b6b", "Iran Cyber Attack on US Grid or Banks",
     "APT33/34 most capable state cyber units. Banks, grids, pipelines at risk."),
    ("~15%",  "#ffc96b", "China Naval Escort of Iranian Oil",
     "Beijing protecting economic interests. De facto Chinese entry into conflict."),
    ("~22%",  "#ffc96b", "Mass Popular Uprising in Iran",
     "Woman Life Freedom 2.0. Economic collapse + war trauma = revolution conditions."),
    ("~20%",  "#9b7fe8", "Saudi Arabia Secret Arms Deal with Israel",
     "Likely already happening via third parties. If exposed, reshapes regional alignment."),
    ("~35%",  "#4a9eff", "China Formal Mediation Offer",
     "Beijing brokered Saudi-Iran 2023. Could re-emerge as Strait access broker."),
]

DARK = dict(
    paper_bgcolor="#0a0c0f",
    plot_bgcolor="#111318",
    font=dict(family="IBM Plex Mono", color="#7a8fa0", size=11),
)

def render(predictor):
    st.markdown("""
    <div style='margin-bottom:20px;'>
        <div style='font-family:"IBM Plex Mono",monospace;font-size:10px;color:#3d4f60;
        text-transform:uppercase;letter-spacing:0.12em;margin-bottom:6px;'>
        MODULE 05 · PREDICTIVE ANALYTICS</div>
        <h1 style='font-size:26px;font-weight:600;color:#c8d4e0;margin:0;'>
        STRATMAP — Predictions & Strategic Models</h1>
        <p style='color:#7a8fa0;font-size:13px;margin-top:6px;'>
        ML-derived scenario probabilities · Oil + casualty trajectory ·
        30/60/90 day forecasts · Black swan matrix
        </p>
    </div>""", unsafe_allow_html=True)

    # ── Scenario donut + breakdown ────────────────────────────────────────
    result   = predictor.predict_scenario(CURRENT_WAR_FEATURES)
    probs    = result["probabilities"]
    labels   = [OUTCOME_LABELS[i] for i in range(5)]
    values   = [round(probs.get(i, 0) * 100, 1) for i in range(5)]
    colors_p = [OUTCOME_COLORS[i] for i in range(5)]

    col1, col2 = st.columns([1, 1])

    with col1:
        st.markdown("""<div style='font-family:"IBM Plex Mono",monospace;font-size:10px;
        color:#3d4f60;text-transform:uppercase;letter-spacing:0.1em;margin-bottom:8px;'>
        SCENARIO PROBABILITY DISTRIBUTION (ML MODEL)</div>""",
        unsafe_allow_html=True)

        fig_pie = go.Figure(go.Pie(
            labels=labels,
            values=values,
            hole=0.55,
            marker_colors=colors_p,
            textinfo="percent",
            textfont=dict(family="IBM Plex Mono", size=11),
            hovertemplate="<b>%{label}</b><br>%{value:.1f}%<extra></extra>",
        ))
        fig_pie.update_layout(
            paper_bgcolor="#0a0c0f",
            plot_bgcolor="#111318",
            font=dict(family="IBM Plex Mono", color="#7a8fa0", size=11),
            height=300,
            showlegend=False,
            margin=dict(l=10, r=10, t=10, b=10),
            annotations=[dict(
                text="ML MODEL", x=0.5, y=0.5,
                font=dict(family="IBM Plex Mono", size=10, color="#3d4f60"),
                showarrow=False
            )],
        )
        st.plotly_chart(fig_pie, use_container_width=True)

    with col2:
        st.markdown("""<div style='font-family:"IBM Plex Mono",monospace;font-size:10px;
        color:#3d4f60;text-transform:uppercase;letter-spacing:0.1em;margin-bottom:10px;'>
        DETAILED BREAKDOWN</div>""", unsafe_allow_html=True)

        for i in range(5):
            p     = probs.get(i, 0) * 100
            c     = OUTCOME_COLORS[i]
            label = OUTCOME_LABELS[i]
            st.markdown(f"""
            <div style='display:flex;align-items:center;gap:10px;margin-bottom:8px;'>
                <div style='width:10px;height:10px;border-radius:50%;
                background:{c};flex-shrink:0;'></div>
                <div style='flex:1;font-size:12px;color:#c8d4e0;'>{label}</div>
                <div style='font-family:"IBM Plex Mono",monospace;font-size:16px;
                font-weight:600;color:{c};'>{p:.1f}%</div>
            </div>
            <div style='height:3px;background:#1e2530;border-radius:2px;margin-bottom:10px;'>
                <div style='height:3px;width:{p:.0f}%;background:{c};
                border-radius:2px;'></div>
            </div>""", unsafe_allow_html=True)

    # ── Oil chart ─────────────────────────────────────────────────────────
    st.markdown("---")
    st.markdown("""<div style='font-family:"IBM Plex Mono",monospace;font-size:10px;
    color:#3d4f60;text-transform:uppercase;letter-spacing:0.1em;margin-bottom:8px;'>
    OIL PRICE TRAJECTORY — DAY 0 TO TODAY ($/BARREL)</div>""",
    unsafe_allow_html=True)

    fig_oil = go.Figure()
    fig_oil.add_trace(go.Scatter(
        x=OIL_DATA["day"],
        y=OIL_DATA["price"],
        mode="lines+markers",
        line=dict(color="#ffc96b", width=2),
        marker=dict(color="#ffc96b", size=5),
        fill="tozeroy",
        fillcolor="rgba(232,169,74,0.07)",
        hovertemplate="Day %{x}: $%{y}/bbl<extra></extra>",
    ))
    for _, row in OIL_DATA[OIL_DATA["event"] != ""].iterrows():
        fig_oil.add_annotation(
            x=row["day"], y=row["price"] + 1.5,
            text=row["event"], showarrow=False,
            font=dict(family="IBM Plex Mono", size=9, color="#7a8fa0"),
        )
    fig_oil.update_layout(
        paper_bgcolor="#0a0c0f",
        plot_bgcolor="#111318",
        font=dict(family="IBM Plex Mono", color="#7a8fa0", size=11),
        height=260,
        margin=dict(l=10, r=10, t=30, b=40),
        xaxis=dict(gridcolor="#1e2530", linecolor="#1e2530",
                   title="Days since war start"),
        yaxis=dict(gridcolor="#1e2530", linecolor="#1e2530",
                   tickprefix="$", range=[80, 112]),
    )
    st.plotly_chart(fig_oil, use_container_width=True)

    # ── Casualty chart ────────────────────────────────────────────────────
    st.markdown("""<div style='font-family:"IBM Plex Mono",monospace;font-size:10px;
    color:#3d4f60;text-transform:uppercase;letter-spacing:0.1em;margin-bottom:8px;'>
    MILITARY CASUALTY ACCUMULATION</div>""", unsafe_allow_html=True)

    fig_cas = go.Figure()
    fig_cas.add_trace(go.Scatter(
        x=CAS_DATA["day"], y=CAS_DATA["iran_mil"],
        name="Iranian Military",
        line=dict(color="#ff6b6b", width=2),
        fill="tozeroy", fillcolor="rgba(224,85,85,0.07)",
        hovertemplate="Day %{x}: Iran Military %{y:,}<extra></extra>",
    ))
    fig_cas.add_trace(go.Scatter(
        x=CAS_DATA["day"], y=CAS_DATA["us_isr"],
        name="US + Israel",
        line=dict(color="#4a9eff", width=2),
        hovertemplate="Day %{x}: US+Israel %{y}<extra></extra>",
    ))
    fig_cas.update_layout(
        paper_bgcolor="#0a0c0f",
        plot_bgcolor="#111318",
        font=dict(family="IBM Plex Mono", color="#7a8fa0", size=11),
        height=260,
        margin=dict(l=10, r=10, t=30, b=40),
        legend=dict(font=dict(family="IBM Plex Mono", size=11, color="#7a8fa0"),
                    bgcolor="rgba(0,0,0,0)"),
        xaxis=dict(gridcolor="#1e2530", linecolor="#1e2530",
                   title="Days since war start"),
        yaxis=dict(gridcolor="#1e2530", linecolor="#1e2530"),
    )
    st.plotly_chart(fig_cas, use_container_width=True)

    # ── 90-day forecast ───────────────────────────────────────────────────
    st.markdown("---")
    st.markdown("""<div style='font-family:"IBM Plex Mono",monospace;font-size:10px;
    color:#3d4f60;text-transform:uppercase;letter-spacing:0.1em;margin-bottom:10px;'>
    90-DAY ML FORECAST — ESCALATION TRAJECTORY</div>""", unsafe_allow_html=True)

    timeline = predictor.predict_timeline(CURRENT_WAR_FEATURES)
    fig_tl   = go.Figure()
    fig_tl.add_trace(go.Scatter(
        x=[f"Day +{t['day']}" for t in timeline],
        y=[t["escalation"] for t in timeline],
        mode="lines+markers",
        line=dict(color="#ffc96b", width=2),
        marker=dict(
            color=[t["predicted_color"] for t in timeline],
            size=12,
            line=dict(color="#0a0c0f", width=1)
        ),
        text=[t["predicted_label"] for t in timeline],
        hovertemplate="<b>%{x}</b><br>Escalation: %{y}/100<br>%{text}<extra></extra>",
        fill="tozeroy",
        fillcolor="rgba(232,169,74,0.05)",
    ))
    fig_tl.update_layout(
        paper_bgcolor="#0a0c0f",
        plot_bgcolor="#111318",
        font=dict(family="IBM Plex Mono", color="#7a8fa0", size=11),
        height=280,
        margin=dict(l=10, r=10, t=10, b=40),
        xaxis=dict(gridcolor="#1e2530", linecolor="#1e2530"),
        yaxis=dict(gridcolor="#1e2530", linecolor="#1e2530",
                   range=[0, 100], title="Escalation Index /100"),
    )
    st.plotly_chart(fig_tl, use_container_width=True)

    st.markdown("""<div style='font-size:11px;color:#3d4f60;font-family:
    "IBM Plex Mono",monospace;margin-top:-10px;'>
    ● Marker color = predicted scenario at that day. Trajectory assumes missile
    depletion, economic pressure build-up, ceasefire talks after Day 45.
    </div>""", unsafe_allow_html=True)

    # ── Wildcard matrix ───────────────────────────────────────────────────
    st.markdown("---")
    st.markdown("""<div style='font-family:"IBM Plex Mono",monospace;font-size:10px;
    color:#3d4f60;text-transform:uppercase;letter-spacing:0.1em;margin-bottom:10px;'>
    BLACK SWAN WILDCARD MATRIX</div>""", unsafe_allow_html=True)

    for prob, color, name, desc in WILDCARDS:
        st.markdown(f"""
        <div style='background:#111318;border:1px solid #1e2530;border-radius:4px;
        padding:11px 16px;margin-bottom:7px;display:flex;gap:16px;
        align-items:flex-start;'>
            <div style='font-family:"IBM Plex Mono",monospace;font-size:18px;
            font-weight:600;color:{color};min-width:55px;'>{prob}</div>
            <div>
                <div style='font-size:13px;font-weight:500;color:#c8d4e0;
                margin-bottom:3px;'>{name}</div>
                <div style='font-size:12px;color:#7a8fa0;line-height:1.5;'>
                {desc}</div>
            </div>
        </div>""", unsafe_allow_html=True)