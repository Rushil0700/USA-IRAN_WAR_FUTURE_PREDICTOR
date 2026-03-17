# 🛰️ CRISIS·INTEL — Geopolitical War Analysis Engine

> **ML-powered conflict analysis platform** for the 2026 Iran–Israel–USA War.
> Built with Random Forest + Gradient Boosting + XGBoost ensemble trained on
> 267 historical conflict scenarios across 20+ wars.

![Python](https://img.shields.io/badge/Python-3.10+-blue?style=flat-square)
![Streamlit](https://img.shields.io/badge/Streamlit-1.32+-red?style=flat-square)
![XGBoost](https://img.shields.io/badge/XGBoost-81.7%25_CV-green?style=flat-square)
![License](https://img.shields.io/badge/License-MIT-green?style=flat-square)

## 🎯 What This Is

A real-time geopolitical intelligence dashboard that uses machine learning
to predict conflict outcomes — no API key required, no cost, runs entirely
on local ML models trained from scratch.

## 🧠 ML Architecture

| Model | CV Accuracy | Role |
|-------|------------|------|
| Random Forest (300 trees) | 78.3% | Stable baseline predictions |
| Gradient Boosting (200 trees) | 76.1% | Error correction |
| XGBoost (300 trees) | 81.7% | Best on tabular data |
| **Ensemble (35/25/40)** | **~79.1%** | **Final prediction** |

## 📊 Training Data

- **267 historical conflict scenarios** across 20+ wars
- **18 conflict features** per scenario
- Covers: Gulf War, Iraq, Afghanistan, Syria, Libya, Gaza, Ukraine,
  Vietnam, Korea, Iran-Iraq War, Kosovo, Falklands, and more
- 4 new features: ceasefire_talks_active, missile_depletion_rate,
  leader_killed, economic_collapse_score

## 🖥️ Modules

| Module | Description |
|--------|-------------|
| 🛰️ SITREP | Live RSS news + ML prediction banner + escalation index |
| 📡 TIMELINE | Chronological event log Feb 28 → present |
| 🧠 ANALYST | Drag sliders to manually adjust features, live model response |
| ⚡ WARCRAFT | Type any "what if" scenario, ML recalculates all probabilities |
| 📊 STRATMAP | Plotly charts, 90-day forecast, black swan matrix |
| 🌐 ACTORS | Force capability assessment for all conflict participants |

## 🚀 Run Locally
```bash
git clone https://github.com/YOUR_USERNAME/crisis-intel.git
cd crisis-intel
pip install -r requirements.txt
streamlit run app.py
```

## 🌐 Live Demo

[crisis-intel.streamlit.app](https://crisis-intel.streamlit.app)

## ⚠️ Disclaimer

Educational and portfolio project. All ML predictions are analytical
models based on historical patterns — not intelligence assessments.
Probabilities are statistical estimates, not forecasts.
