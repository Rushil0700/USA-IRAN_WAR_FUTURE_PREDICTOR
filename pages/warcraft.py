import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import streamlit as st
from data.training_data import OUTCOME_LABELS, OUTCOME_COLORS
from models.conflict_model import CURRENT_WAR_FEATURES

EXAMPLES = [
    "Iran detonates a low-yield nuclear device over the Persian Gulf as a warning shot",
    "China sends 3 naval destroyers to escort Iranian oil tankers through the Strait of Hormuz",
    "Israel assassinates Mojtaba Khamenei, Iran's new Supreme Leader",
    "A massive Iranian cyberattack takes down the US Eastern Seaboard power grid",
    "Saudi Arabia secretly begins supplying air defense missiles to Israel",
    "Russia activates S-400 systems in Syria to shoot down US aircraft",
    "Iran-linked sleeper cells execute simultaneous attacks in NYC, London, and Paris",
    "The IRGC stages an internal coup against Mojtaba and sues for immediate peace",
    "Iran announces its ballistic missile stocks are fully depleted",
    "Houthis re-activate and begin sinking oil tankers in the Red Sea again",
    "Turkey threatens to block Bosphorus to US warships citing NATO Article 4",
    "India declares neutrality and begins buying discounted Iranian oil",
    "Iran opens back-channel ceasefire talks through Oman intermediaries",
    "Israel runs out of Arrow-3 interceptors — Iranian missiles hitting Tel Aviv",
]

def render(predictor):
    st.markdown("""
    <div style='margin-bottom:20px;'>
        <div style='font-family:"IBM Plex Mono",monospace;font-size:10px;color:#3d4f60;
        text-transform:uppercase;letter-spacing:0.12em;margin-bottom:6px;'>
        MODULE 04 · CUSTOM SCENARIO LABORATORY</div>
        <h1 style='font-size:26px;font-weight:600;color:#c8d4e0;margin:0;'>
        WARCRAFT — ML Scenario Injection Lab</h1>
        <p style='color:#7a8fa0;font-size:13px;margin-top:6px;'>
        Type any hypothetical event → ML model recalculates all scenario probabilities,
        escalation index, and probability shifts in real time. No API needed.
        </p>
    </div>""", unsafe_allow_html=True)

    st.markdown("""
    <div style='background:rgba(232,169,74,0.07);border:1px solid rgba(232,169,74,0.2);
    border-radius:4px;padding:10px 16px;margin-bottom:18px;'>
        <span style='font-family:"IBM Plex Mono",monospace;font-size:11px;
        color:#ffc96b;'>⚡ WARCRAFT ENGINE — </span>
        <span style='font-size:12px;color:#7a8fa0;'>
        Injects your scenario into the 3-model ensemble. Keyword parser extracts
        conflict features, reruns RF+GB+XGB, shows before/after probability shifts.
        </span>
    </div>""", unsafe_allow_html=True)

    # Example scenarios
    st.markdown("""<div style='font-family:"IBM Plex Mono",monospace;font-size:10px;
    color:#3d4f60;text-transform:uppercase;letter-spacing:0.1em;margin-bottom:8px;'>
    EXAMPLE SCENARIO INJECTIONS — CLICK TO LOAD</div>""", unsafe_allow_html=True)

    cols = st.columns(2)
    for i, ex in enumerate(EXAMPLES):
        with cols[i % 2]:
            if st.button(f"💉 {ex[:68]}{'...' if len(ex)>68 else ''}",
                         key=f"ex_{i}", use_container_width=True):
                st.session_state.wc_text = ex

    st.markdown("<div style='margin-top:14px;'></div>", unsafe_allow_html=True)

    # Input console
    st.markdown("""<div style='font-family:"IBM Plex Mono",monospace;font-size:10px;
    color:#3d4f60;text-transform:uppercase;letter-spacing:0.1em;margin-bottom:8px;'>
    🧪 SCENARIO INJECTION CONSOLE</div>""", unsafe_allow_html=True)

    scenario = st.text_area(
        "Scenario",
        value=st.session_state.get("wc_text",""),
        placeholder="Describe any hypothetical event in plain English.\n"
                    "Examples:\n"
                    "• What if Iran fires a hypersonic at Dimona nuclear facility?\n"
                    "• What if Hezbollah captures 20 Israeli soldiers?\n"
                    "• What if oil hits $200/barrel triggering global recession?",
        height=110, key="wc_input", label_visibility="collapsed"
    )

    c1,c2,c3 = st.columns(3)
    with c1:
        intensity = st.selectbox("Intensity", [
            "LOW — Minor incident",
            "MEDIUM — Significant escalation",
            "HIGH — Major escalation",
            "EXTREME — Civilization-level event"
        ])
    with c2:
        region = st.selectbox("Region", [
            "Iran","Israel","Lebanon","Persian Gulf / Strait",
            "Gulf States","USA / Western","Global / Multiple"
        ])
    with c3:
        st.markdown("<br>", unsafe_allow_html=True)
        run = st.button("🚀 INJECT SCENARIO", use_container_width=True, type="primary")

    # Baseline
    st.markdown("<div style='margin-top:16px;'></div>", unsafe_allow_html=True)
    st.markdown("""<div style='font-family:"IBM Plex Mono",monospace;font-size:10px;
    color:#3d4f60;text-transform:uppercase;letter-spacing:0.1em;margin-bottom:8px;'>
    BASELINE — PRE-INJECTION PROBABILITIES (Day 18)</div>""", unsafe_allow_html=True)

    base_result = predictor.predict_scenario(CURRENT_WAR_FEATURES)
    base_esc    = predictor.predict_escalation_index(CURRENT_WAR_FEATURES)

    cols = st.columns(5)
    for col, i in zip(cols, range(5)):
        with col:
            p = base_result["probabilities"].get(i, 0)
            st.markdown(f"""
            <div style='background:#111318;border:1px solid #1e2530;border-radius:4px;
            padding:10px;text-align:center;'>
                <div style='font-size:10px;color:#7a8fa0;margin-bottom:4px;
                line-height:1.3;'>{OUTCOME_LABELS[i]}</div>
                <div style='font-family:"IBM Plex Mono",monospace;font-size:20px;
                font-weight:600;color:{OUTCOME_COLORS[i]};'>{p*100:.1f}%</div>
            </div>""", unsafe_allow_html=True)

    # Run injection
    if run and scenario:
        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown(f"""
        <div style='background:rgba(224,85,85,0.07);border:1px solid rgba(224,85,85,0.2);
        border-radius:4px;padding:14px 16px;margin-bottom:16px;'>
            <div style='font-family:"IBM Plex Mono",monospace;font-size:10px;
            color:#ff6b6b;text-transform:uppercase;letter-spacing:0.08em;margin-bottom:6px;'>
            🚨 SCENARIO INJECTED · {intensity.split("—")[0].strip().upper()} · {region}
            </div>
            <div style='font-size:14px;color:#c8d4e0;font-weight:500;'>
            "{scenario}"</div>
        </div>""", unsafe_allow_html=True)

        with st.spinner("⚡ Running RF + GB + XGBoost on modified features..."):
            result = predictor.inject_scenario(
                CURRENT_WAR_FEATURES, scenario, intensity, region
            )

        shifts  = result["probability_shifts"]
        new_esc = result["escalation_after"]
        esc_delta = round(new_esc - base_esc, 1)
        esc_color = "#ff6b6b" if esc_delta > 0 else "#4caf7d"

        # Probability shifts
        st.markdown("""<div style='font-family:"IBM Plex Mono",monospace;font-size:10px;
        color:#3d4f60;text-transform:uppercase;letter-spacing:0.1em;margin-bottom:10px;'>
        PROBABILITY SHIFT — BEFORE vs AFTER INJECTION</div>""", unsafe_allow_html=True)

        for i in range(5):
            s = shifts[i]
            delta_color = "#4caf7d" if s["delta"] > 0 else "#ff6b6b" if s["delta"] < 0 else "#7a8fa0"
            delta_str   = f"+{s['delta']:.1f}%" if s["delta"] > 0 else f"{s['delta']:.1f}%"
            st.markdown(f"""
            <div style='background:#111318;border:1px solid #1e2530;border-radius:4px;
            padding:10px 14px;margin-bottom:6px;display:flex;align-items:center;gap:12px;'>
                <div style='width:185px;font-size:12px;color:#c8d4e0;'>{s["label"]}</div>
                <div style='font-family:"IBM Plex Mono",monospace;font-size:12px;
                color:#7a8fa0;width:52px;'>{s["before"]:.1f}%</div>
                <div style='flex:1;height:6px;background:#1e2530;border-radius:3px;'>
                    <div style='height:6px;width:{s["after"]:.0f}%;
                    background:{s["color"]};border-radius:3px;'></div>
                </div>
                <div style='font-family:"IBM Plex Mono",monospace;font-size:13px;
                font-weight:600;color:{s["color"]};width:52px;'>{s["after"]:.1f}%</div>
                <div style='font-family:"IBM Plex Mono",monospace;font-size:12px;
                font-weight:600;color:{delta_color};width:55px;'>{delta_str}</div>
            </div>""", unsafe_allow_html=True)

        # Escalation shift
        st.markdown(f"""
        <div style='background:#111318;border:1px solid #1e2530;border-radius:4px;
        padding:14px 18px;margin-top:14px;display:flex;gap:28px;align-items:center;
        flex-wrap:wrap;'>
            <div>
                <div style='font-family:"IBM Plex Mono",monospace;font-size:10px;
                color:#3d4f60;text-transform:uppercase;margin-bottom:4px;'>
                ESCALATION INDEX SHIFT</div>
                <div style='font-family:"IBM Plex Mono",monospace;font-size:11px;
                color:#7a8fa0;'>Before: <span style='color:#ffc96b;'>{base_esc}/100</span>
                &nbsp;→&nbsp; After: <span style='color:{esc_color};'>{new_esc}/100</span>
                &nbsp;(<span style='color:{esc_color};font-weight:600;'>
                {("+" if esc_delta>0 else "")}{esc_delta}</span>)</div>
            </div>
            <div>
                <div style='font-family:"IBM Plex Mono",monospace;font-size:10px;
                color:#3d4f60;text-transform:uppercase;margin-bottom:4px;'>
                NEW PREDICTED OUTCOME</div>
                <div style='font-size:16px;font-weight:600;
                color:{result["new_predicted_color"]};'>
                {result["new_predicted_label"]}</div>
            </div>
        </div>""", unsafe_allow_html=True)

        # Feature changes
        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown("""<div style='font-family:"IBM Plex Mono",monospace;font-size:10px;
        color:#3d4f60;text-transform:uppercase;letter-spacing:0.1em;margin-bottom:8px;'>
        FEATURES MODIFIED BY SCENARIO PARSER</div>""", unsafe_allow_html=True)

        modified = result["modified_features"]
        changes  = [(k, CURRENT_WAR_FEATURES.get(k,0), modified[k])
                    for k in modified
                    if modified[k] != CURRENT_WAR_FEATURES.get(k,0)]

        if changes:
            for feat, before, after in changes:
                st.markdown(f"""
                <div style='font-family:"IBM Plex Mono",monospace;font-size:11px;
                color:#7a8fa0;padding:3px 0;border-bottom:1px solid #1e2530;
                display:flex;gap:10px;'>
                    <span style='color:#4a9eff;width:220px;'>{feat}</span>
                    <span>{before} → <span style='color:#ffc96b;'>{after}</span></span>
                </div>""", unsafe_allow_html=True)
        else:
            st.markdown("""<div style='font-size:12px;color:#7a8fa0;'>
            No features modified — try adding more specific keywords
            (e.g. nuclear, ceasefire, proxy, strait, assassin)</div>""",
            unsafe_allow_html=True)

    elif run and not scenario:
        st.warning("⚠ Enter a scenario to inject.")