import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import streamlit as st
from data.training_data import OUTCOME_LABELS

EVENTS = [
    {"date":"Feb 28 2026 · Day 1","title":"Operation Epic Fury — Khamenei Assassinated",
     "desc":"US and Israel launch surprise strikes. Supreme Leader Khamenei killed. 40 Iranian officials dead. Iran declares 40 days mourning. IRGC on maximum alert.","severity":"critical","tags":["Airstrike","Assassination","Day 1"],"source":"CENTCOM"},
    {"date":"Feb 28 2026 · Day 1 (hours later)","title":"Iran Fires First Retaliatory Salvo",
     "desc":"Iran launches 200+ missiles and drones at Israel, US bases, Gulf states. Ballistic missile hits Beit Shemesh — 9 killed, 20+ injured. Tel Aviv explosions. Iron Dome intercepts 70%.","severity":"critical","tags":["Missile Strike","Retaliation","Israel"],"source":"IDF / Fars News"},
    {"date":"Mar 1 2026 · Day 2","title":"Gulf-Wide Strike Wave",
     "desc":"Bahrain Juffair base hit. Qatar Al Udeid struck. Oman Duqm port targeted. Erbil airport attacked. UAE, Jordan, Kuwait all report incidents.","severity":"high","tags":["Gulf States","US Bases"],"source":"Regional governments"},
    {"date":"Mar 2 2026 · Day 3","title":"Tehran Military Decapitation Strikes",
     "desc":"Malek-Ashtar IRGC HQ destroyed. Defense Minister Nasirzadeh and IRGC commander Pakpour both killed. Parliament building targeted. State broadcaster IRIB hit.","severity":"critical","tags":["Decapitation","Tehran","IRGC"],"source":"CENTCOM briefing"},
    {"date":"Mar 5 2026 · Day 6","title":"Iran Reports 500 Missiles + 2,000 Drones Fired",
     "desc":"Fars News confirms 500+ ballistic missiles and ~2,000 drones since Day 1. 40% aimed at Israel, 60% at US targets. Missile rates declining — depletion signal.","severity":"high","tags":["Missile Count","Depletion","Day 6"],"source":"Fars News / ACLED"},
    {"date":"Mar 10 2026 · Day 11","title":"CENTCOM: 5,000+ Targets Struck in Iran",
     "desc":"US announces over 5,000 targets hit inside Iran. Iranian military casualties exceed 3,000. 50+ naval vessels sunk. ACLED records 2,000 distinct conflict events.","severity":"critical","tags":["CENTCOM","Naval War","Escalation"],"source":"CENTCOM official"},
    {"date":"Mar 11 2026 · Day 12","title":"Trump: Iran 'Wants to Make a Deal'",
     "desc":"Trump tells NBC terms not good enough yet. Begins push for naval coalition to reopen Strait of Hormuz. Israel critically low on missile interceptors per Semafor.","severity":"medium","tags":["Diplomacy","Trump","Strait"],"source":"NBC / Semafor"},
    {"date":"Mar 13 2026 · Day 14","title":"Ali Larijani Assassinated by Israel",
     "desc":"Israel claims assassination of Larijani, Secretary of Iran's Supreme National Security Council. Iranian military death toll 3,000–4,400. Oil hits $103.","severity":"critical","tags":["Assassination","Larijani","Escalation"],"source":"IDF / Reuters"},
    {"date":"Mar 14–15 2026 · Day 15–16","title":"Isfahan Struck. Riyadh Drones Intercepted.",
     "desc":"US-Israel attack Isfahan — nuclear-adjacent infrastructure. Saudi Arabia intercepts 4 drones over Riyadh. UAE's Al Dhafra base hit again. Iran claims 700 missiles + 3,600 drones total.","severity":"critical","tags":["Nuclear Sites","Saudi Arabia","Isfahan"],"source":"Saudi MoD / IDF"},
    {"date":"Mar 17 2026 · Day 18","title":"Israel Launches Lebanon Ground Invasion",
     "desc":"Israel begins ground operation southern Lebanon. Hundreds of thousands displaced. Defense Min Katz says occupation may be indefinite. EU declines to expand naval ops.","severity":"critical","tags":["Lebanon","Ground War","Hezbollah","Day 18"],"source":"IDF / BBC"},
]

SEV_STYLE = {
    "critical": ("#ff6b6b", "#1a1215"),
    "high":     ("#ffc96b", "#191610"),
    "medium":   ("#4a9eff", "#101520"),
    "low":      ("#4caf7d", "#101812"),
}

def render():
    st.markdown("""
    <div style='margin-bottom:20px;'>
        <div style='font-family:"IBM Plex Mono",monospace;font-size:10px;color:#3d4f60;
        text-transform:uppercase;letter-spacing:0.12em;margin-bottom:6px;'>
        MODULE 02 · SIGNALS INTELLIGENCE</div>
        <h1 style='font-size:26px;font-weight:600;color:#c8d4e0;margin:0;'>
        SIGINT — Conflict Event Timeline</h1>
        <p style='color:#7a8fa0;font-size:13px;margin-top:6px;'>
        Feb 28 → Present · Sourced from CENTCOM, IDF, Reuters, ACLED · Filterable by severity
        </p>
    </div>""", unsafe_allow_html=True)

    col1, col2 = st.columns([2,3])
    with col1:
        sev_filter = st.selectbox("Filter severity",
            ["ALL","CRITICAL","HIGH","MEDIUM","LOW"], key="sev_filter")
    with col2:
        search = st.text_input("Search events",
            placeholder="e.g. missiles, Lebanon, Khamenei...", key="search",
            label_visibility="collapsed")

    # Stats
    counts = {s: sum(1 for e in EVENTS if e["severity"]==s)
              for s in ["critical","high","medium","low"]}
    c1,c2,c3,c4 = st.columns(4)
    for col,(sev,label,color) in zip([c1,c2,c3,c4],[
        ("critical","CRITICAL","#ff6b6b"),
        ("high","HIGH","#ffc96b"),
        ("medium","MEDIUM","#4a9eff"),
        ("low","LOW","#4caf7d"),
    ]):
        with col:
            st.markdown(f"""
            <div style='background:#111318;border:1px solid #1e2530;border-radius:4px;
            padding:10px 14px;text-align:center;margin-bottom:14px;'>
                <div style='font-family:"IBM Plex Mono",monospace;font-size:22px;
                font-weight:600;color:{color};'>{counts[sev]}</div>
                <div style='font-size:10px;color:#3d4f60;font-family:"IBM Plex Mono",
                monospace;text-transform:uppercase;letter-spacing:0.06em;'>{label}</div>
            </div>""", unsafe_allow_html=True)

    st.markdown("""<div style='font-family:"IBM Plex Mono",monospace;font-size:10px;
    color:#3d4f60;text-transform:uppercase;letter-spacing:0.1em;margin-bottom:14px;
    padding-bottom:6px;border-bottom:1px solid #1e2530;'>
    CHRONOLOGICAL EVENT LOG — NEWEST FIRST</div>""", unsafe_allow_html=True)

    for event in reversed(EVENTS):
        if sev_filter != "ALL" and event["severity"].upper() != sev_filter:
            continue
        if search and search.lower() not in (event["title"]+event["desc"]+event["date"]).lower():
            continue

        color, bg = SEV_STYLE.get(event["severity"], ("#c8d4e0","#111318"))
        tags_html = " ".join([
            f'<span style="font-size:10px;padding:1px 7px;border-radius:2px;'
            f'border:1px solid {color}55;color:{color};background:{color}15;'
            f'margin-right:3px;">{t}</span>' for t in event["tags"]
        ])

        st.markdown(f"""
        <div style='background:{bg};border-left:3px solid {color};
        border-top:1px solid #1e2530;border-right:1px solid #1e2530;
        border-bottom:1px solid #1e2530;border-radius:0 4px 4px 0;
        padding:13px 16px;margin-bottom:8px;'>
            <div style='display:flex;justify-content:space-between;
            flex-wrap:wrap;gap:6px;margin-bottom:5px;'>
                <div style='font-family:"IBM Plex Mono",monospace;font-size:10px;
                color:#3d4f60;'>{event["date"]}</div>
                <div style='display:flex;gap:10px;'>
                    <span style='font-family:"IBM Plex Mono",monospace;font-size:10px;
                    color:{color};font-weight:600;'>● {event["severity"].upper()}</span>
                    <span style='font-size:10px;color:#3d4f60;font-family:
                    "IBM Plex Mono",monospace;'>SRC: {event["source"]}</span>
                </div>
            </div>
            <div style='font-size:14px;font-weight:500;color:#c8d4e0;
            margin-bottom:5px;'>{event["title"]}</div>
            <div style='font-size:12px;color:#7a8fa0;line-height:1.6;
            margin-bottom:7px;'>{event["desc"]}</div>
            <div>{tags_html}</div>
        </div>""", unsafe_allow_html=True)