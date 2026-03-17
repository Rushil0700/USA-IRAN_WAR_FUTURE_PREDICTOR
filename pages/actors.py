import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import streamlit as st

ACTORS = [
    {
        "flag":"🇺🇸","name":"United States",
        "metrics":[("Air Power",95,"#4a9eff"),("Naval Power",90,"#4a9eff"),
                   ("Political Will",70,"#ffc96b"),("Domestic Support",52,"#ffc96b")],
        "dead":13,
        "assets":"B-2, B-52, F-35, PrSM (first combat use), 20+ weapons systems deployed",
        "status":"Offensive posture. Seeking naval coalition for Strait. Trump signals 'weeks' to end. 5,000+ targets struck. Facing domestic political pressure.",
        "objective":"Dismantle Iranian nuclear program, reopen Strait of Hormuz",
        "next":"Diplomatic outreach + coalition building for Strait naval operation",
    },
    {
        "flag":"🇮🇱","name":"Israel",
        "metrics":[("Air Power",80,"#4a9eff"),("Interceptors Remaining",20,"#ff6b6b"),
                   ("Ground Ops",65,"#ffc96b"),("Strategic Depth",55,"#ffc96b")],
        "dead":45,
        "assets":"F-35I Adir, Arrow-3 (depleted), David's Sling, Iron Dome, Merkava IV in Lebanon",
        "status":"CRITICAL: Ballistic missile interceptors severely depleted. Planning thousands more strikes. Lebanon ground invasion Day 1. Two-front war.",
        "objective":"Permanently destroy Iran's nuclear/military capacity, eliminate Hezbollah threat",
        "next":"Deepen Lebanon operation, continue Iran strikes, emergency US interceptor resupply",
    },
    {
        "flag":"🇮🇷","name":"Iran (Islamic Republic)",
        "metrics":[("Missile Stocks",28,"#ff6b6b"),("Naval Assets",22,"#ff6b6b"),
                   ("IRGC Cohesion",52,"#ffc96b"),("Regime Stability",33,"#ff6b6b")],
        "dead":4400,
        "assets":"Shahed drones, Fattah-2 hypersonics, Zolfaghar ballistic, Qaher naval mines",
        "status":"Khamenei killed. Mojtaba new Supreme Leader. Missile rates declining sharply. Open to Strait talks but NOT ceasefire. IRGC hardliners vs pragmatists.",
        "objective":"Regime survival, inflict maximum costs, retain nuclear option",
        "next":"Shift to drone + cyber + proxy asymmetric tactics as missiles deplete",
    },
    {
        "flag":"🇱🇧","name":"Hezbollah / Lebanon",
        "metrics":[("Fighting Capacity",55,"#ffc96b"),("Iranian Supply",30,"#ff6b6b"),
                   ("Political Support",20,"#ff6b6b"),("Tunnel Network",70,"#ffc96b")],
        "dead":300,
        "assets":"Kornet ATGMs, Katyusha rockets, Radwan special forces, tunnel network",
        "status":"Lebanese government banned military activities. Israeli ground invasion underway. Firing from south. Cut off from Iranian supplies.",
        "objective":"Defend Lebanese territory, maintain political role",
        "next":"Tunnel-based defense, asymmetric resistance to Israeli ground forces",
    },
    {
        "flag":"🇾🇪","name":"Houthis (Ansar Allah)",
        "metrics":[("Activity Level",10,"#4caf7d"),("Re-entry Risk",45,"#ffc96b"),
                   ("Capability Intact",60,"#ffc96b"),("Iran Coordination",25,"#ff6b6b")],
        "dead":0,
        "assets":"Dormant — Shahed drones, anti-ship missiles, Red Sea mining capability",
        "status":"Leadership in hiding. No attacks since Oct 2025. Cut off from Iran. Could re-activate — major strategic wildcard.",
        "objective":"Survive, re-enter conflict if Iranian directive resumes",
        "next":"Watch and wait — potential activation within weeks if ordered",
    },
    {
        "flag":"🌍","name":"International Community",
        "metrics":[("Western Unity",38,"#ffc96b"),("UN Effectiveness",8,"#ff6b6b"),
                   ("Mediation Prospects",25,"#ff6b6b"),("China-Russia Alignment",72,"#ffc96b")],
        "dead":0,
        "assets":"UK/France naval assets in region, not in combat",
        "status":"UK/France/Germany condemn Iranian strikes but oppose regime change. EU declined naval expansion. China/Russia blocking UN action. Arab states publicly neutral.",
        "objective":"De-escalation, oil supply security, avoid regional conflagration",
        "next":"China may attempt mediation for Strait access deal",
    },
]

def meter(label, val, color):
    st.markdown(f"""
    <div style='margin-bottom:9px;'>
        <div style='display:flex;justify-content:space-between;margin-bottom:3px;'>
            <span style='font-size:12px;color:#7a8fa0;'>{label}</span>
            <span style='font-family:"IBM Plex Mono",monospace;font-size:12px;
            color:{color};'>{val}%</span>
        </div>
        <div style='height:5px;background:#1e2530;border-radius:3px;'>
            <div style='height:5px;width:{val}%;background:{color};
            border-radius:3px;'></div>
        </div>
    </div>""", unsafe_allow_html=True)

def render():
    st.markdown("""
    <div style='margin-bottom:20px;'>
        <div style='font-family:"IBM Plex Mono",monospace;font-size:10px;color:#3d4f60;
        text-transform:uppercase;letter-spacing:0.12em;margin-bottom:6px;'>
        MODULE 06 · FORCE ASSESSMENT</div>
        <h1 style='font-size:26px;font-weight:600;color:#c8d4e0;margin:0;'>
        ACTORS — Conflict Participant Analysis</h1>
        <p style='color:#7a8fa0;font-size:13px;margin-top:6px;'>
        Military capability meters · Current posture · Stated objectives · Predicted next moves
        </p>
    </div>""", unsafe_allow_html=True)

    for actor in ACTORS:
        with st.expander(f"{actor['flag']}  {actor['name']}", expanded=True):
            c1, c2 = st.columns([3,2])
            with c1:
                st.markdown("""<div style='font-family:"IBM Plex Mono",monospace;
                font-size:10px;color:#3d4f60;text-transform:uppercase;
                letter-spacing:0.08em;margin-bottom:10px;'>
                CAPABILITY METERS</div>""", unsafe_allow_html=True)
                for label, val, color in actor["metrics"]:
                    meter(label, val, color)
                st.markdown(f"""
                <div style='background:#0a0c0f;border:1px solid #1e2530;border-radius:3px;
                padding:9px 12px;margin-top:8px;'>
                    <div style='font-size:10px;color:#3d4f60;font-family:"IBM Plex Mono",
                    monospace;margin-bottom:3px;text-transform:uppercase;'>ASSETS DEPLOYED</div>
                    <div style='font-size:12px;color:#7a8fa0;'>{actor["assets"]}</div>
                </div>""", unsafe_allow_html=True)

            with c2:
                for label, content, border_color in [
                    ("CURRENT STATUS",     actor["status"],    "#ff6b6b"),
                    ("STATED OBJECTIVE",   actor["objective"], "#4a9eff"),
                    ("PREDICTED NEXT MOVE",actor["next"],      "#4caf7d"),
                ]:
                    st.markdown(f"""
                    <div style='font-family:"IBM Plex Mono",monospace;font-size:10px;
                    color:#3d4f60;text-transform:uppercase;letter-spacing:0.08em;
                    margin-bottom:5px;margin-top:10px;'>{label}</div>
                    <div style='background:#0a0c0f;border-left:3px solid {border_color};
                    padding:9px 12px;font-size:12px;color:#7a8fa0;line-height:1.6;'>
                    {content}</div>""", unsafe_allow_html=True)

                if actor["dead"] > 0:
                    st.markdown(f"""
                    <div style='margin-top:10px;font-family:"IBM Plex Mono",monospace;
                    font-size:11px;color:#ff6b6b;'>
                    ● Confirmed KIA: {actor["dead"]:,}</div>""",
                    unsafe_allow_html=True)