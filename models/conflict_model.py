"""
models/conflict_model.py
Three ML models: RandomForest + GradientBoosting + XGBoost
Ensemble blended for maximum accuracy.
"""

import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import cross_val_score, GridSearchCV
from sklearn.calibration import CalibratedClassifierCV
from xgboost import XGBClassifier
import warnings
warnings.filterwarnings("ignore")

from data.training_data import get_training_data, FEATURE_COLUMNS, OUTCOME_LABELS, OUTCOME_COLORS


class ConflictPredictor:

    def __init__(self):
        self.rf_model  = None
        self.gb_model  = None
        self.xgb_model = None
        self.scaler    = StandardScaler()
        self.is_trained = False
        self.feature_importances = {}
        self.cv_scores = {}
        self.train()

    # ── Training ─────────────────────────────────────────────────────────────

    def train(self):
        df = get_training_data()
        X  = df[FEATURE_COLUMNS].values
        y  = df["outcome"].values
        X_scaled = self.scaler.fit_transform(X)

        # ── Model 1: Random Forest ────────────────────────────────────────
        # 300 trees, deeper than before, balanced classes
        rf_base = RandomForestClassifier(
            n_estimators=300,
            max_depth=10,
            min_samples_leaf=2,
            min_samples_split=4,
            max_features="sqrt",
            class_weight="balanced",
            random_state=42,
            n_jobs=-1          # use ALL CPU cores in parallel
        )
        self.rf_model = CalibratedClassifierCV(rf_base, cv=5)
        self.rf_model.fit(X_scaled, y)

        # ── Model 2: Gradient Boosting ────────────────────────────────────
        # Slower learning rate + more trees = better generalisation
        gb_base = GradientBoostingClassifier(
            n_estimators=200,
            learning_rate=0.05,
            max_depth=5,
            subsample=0.8,
            min_samples_leaf=2,
            random_state=42
        )
        self.gb_model = CalibratedClassifierCV(gb_base, cv=5)
        self.gb_model.fit(X_scaled, y)

        # ── Model 3: XGBoost ─────────────────────────────────────────────
        # Best for structured/tabular data — adds L1+L2 regularisation
        xgb_base = XGBClassifier(
            n_estimators=300,
            learning_rate=0.05,
            max_depth=6,
            subsample=0.8,
            colsample_bytree=0.8,   # like max_features — 80% of cols per tree
            reg_alpha=0.1,          # L1 regularisation (Lasso)
            reg_lambda=1.0,         # L2 regularisation (Ridge)
            use_label_encoder=False,
            eval_metric="mlogloss",
            random_state=42,
            n_jobs=-1
        )
        self.xgb_model = CalibratedClassifierCV(xgb_base, cv=5)
        self.xgb_model.fit(X_scaled, y)

        # ── Feature importances from raw RF ──────────────────────────────
        raw_rf = RandomForestClassifier(
            n_estimators=300, max_depth=10,
            min_samples_leaf=2, class_weight="balanced",
            random_state=42, n_jobs=-1
        )
        raw_rf.fit(X_scaled, y)
        self.feature_importances = dict(
            zip(FEATURE_COLUMNS, raw_rf.feature_importances_)
        )

        # ── Cross-validation scores ───────────────────────────────────────
        raw_gb = GradientBoostingClassifier(
            n_estimators=200, learning_rate=0.05,
            max_depth=5, subsample=0.8, random_state=42
        )
        raw_xgb = XGBClassifier(
            n_estimators=300, learning_rate=0.05,
            max_depth=6, subsample=0.8, colsample_bytree=0.8,
            reg_alpha=0.1, reg_lambda=1.0,
            eval_metric="mlogloss", random_state=42, n_jobs=-1
        )
        rf_cv  = cross_val_score(raw_rf,  X_scaled, y, cv=5, scoring="accuracy")
        gb_cv  = cross_val_score(raw_gb,  X_scaled, y, cv=5, scoring="accuracy")
        xgb_cv = cross_val_score(raw_xgb, X_scaled, y, cv=5, scoring="accuracy")

        self.cv_scores = {
            "random_forest":      rf_cv,
            "gradient_boosting":  gb_cv,
            "xgboost":            xgb_cv,
        }
        self.is_trained    = True
        self.training_size = len(df)

    # ── Core Prediction ───────────────────────────────────────────────────────

    def predict_scenario(self, features: dict) -> dict:
        X        = self._features_to_array(features)
        X_scaled = self.scaler.transform(X)

        rf_probs  = self.rf_model.predict_proba(X_scaled)[0]
        gb_probs  = self.gb_model.predict_proba(X_scaled)[0]
        xgb_probs = self.xgb_model.predict_proba(X_scaled)[0]

        # Ensemble weights: XGB 40% + RF 35% + GB 25%
        # XGBoost gets highest weight — best on tabular data
        blended = 0.35 * rf_probs + 0.25 * gb_probs + 0.40 * xgb_probs

        classes   = self.rf_model.classes_
        prob_dict = {int(c): 0.0 for c in range(5)}
        for i, c in enumerate(classes):
            prob_dict[int(c)] = float(blended[i])

        predicted_class = max(prob_dict, key=prob_dict.get)
        confidence      = prob_dict[predicted_class]

        return {
            "predicted_outcome": predicted_class,
            "predicted_label":   OUTCOME_LABELS[predicted_class],
            "predicted_color":   OUTCOME_COLORS[predicted_class],
            "probabilities":     prob_dict,
            "confidence":        confidence,
            "rf_probs":          {int(c): float(p) for c, p in zip(classes, rf_probs)},
            "gb_probs":          {int(c): float(p) for c, p in zip(classes, gb_probs)},
            "xgb_probs":         {int(c): float(p) for c, p in zip(classes, xgb_probs)},
        }

    def predict_escalation_index(self, features: dict) -> float:
        f = features
        score = (
            min(f.get("days_active",         0) / 90  * 12, 12) +
            min(f.get("missiles_fired",       0) / 1000 * 12, 12) +
            f.get("nuclear_risk",             0) / 4   * 20 +
            f.get("strait_blocked",           0)        * 10 +
            min(f.get("oil_price_spike",      0) / 100  * 8,  8)  +
            min(f.get("casualties_total",     0) / 500  * 8,  8)  +
            f.get("proxy_active",             0)        * 5  +
            f.get("us_involved",              0)        * 4  +
            f.get("leader_killed",            0)        * 6  +
            f.get("missile_depletion_rate",   0) / 3    * 4  +
            f.get("economic_collapse_score",  0) / 3    * 5  +
            (3 - f.get("international_unity", 1)) / 3   * 6
        )
        return round(min(score, 100), 1)

    def predict_timeline(self, features: dict) -> list:
        timeline = []
        for day in [0, 7, 14, 21, 30, 45, 60, 75, 90]:
            sim = dict(features)
            sim["days_active"]            = features.get("days_active", 0) + day
            sim["missiles_fired"]         = min(features.get("missiles_fired", 0) + day * 6, 1000)
            sim["missile_depletion_rate"] = min(int(day / 30), 3)
            sim["oil_price_spike"]        = features.get("oil_price_spike", 0) + max(0, 30 - day) * 0.5
            sim["casualties_total"]       = features.get("casualties_total", 0) + day * 0.12
            sim["economic_pressure"]      = min(features.get("economic_pressure", 0) + (1 if day > 30 else 0), 3)
            sim["economic_collapse_score"]= min(features.get("economic_collapse_score", 0) + (1 if day > 45 else 0), 3)
            sim["domestic_pressure"]      = min(features.get("domestic_pressure", 0) + (1 if day > 45 else 0), 3)
            sim["ceasefire_talks_active"] = 1 if day >= 45 else features.get("ceasefire_talks_active", 0)

            esc  = self.predict_escalation_index(sim)
            pred = self.predict_scenario(sim)
            timeline.append({
                "day":             day,
                "escalation":      esc,
                "probabilities":   pred["probabilities"],
                "predicted_label": pred["predicted_label"],
                "predicted_color": pred["predicted_color"],
            })
        return timeline

    # ── WARCRAFT Scenario Injection ───────────────────────────────────────────

    def inject_scenario(self, base_features: dict, event_text: str,
                        intensity: str, region: str) -> dict:
        modified = dict(base_features)
        text     = event_text.lower()

        # Keyword-driven feature modification
        if any(w in text for w in ["nuclear","nuke","radiological","dirty bomb","wmd"]):
            modified["nuclear_risk"]        = 4
            modified["oil_price_spike"]     = min(base_features.get("oil_price_spike",0) + 70, 150)
            modified["international_unity"] = max(base_features.get("international_unity",1) - 1, 0)

        if any(w in text for w in ["ceasefire","deal","negotiate","peace","talks","agreement"]):
            modified["ceasefire_talks_active"] = 1
            modified["international_unity"]    = min(base_features.get("international_unity",1) + 2, 3)
            modified["domestic_pressure"]      = min(base_features.get("domestic_pressure",0) + 2, 3)
            modified["war_duration_cap"]       = min(base_features.get("war_duration_cap",0) + 2, 3)
            modified["missile_depletion_rate"] = min(base_features.get("missile_depletion_rate",0) + 1, 3)

        if any(w in text for w in ["china","russia","nato","intervene","third party","escalate globally"]):
            modified["nuclear_risk"]        = min(base_features.get("nuclear_risk",0) + 2, 4)
            modified["international_unity"] = max(base_features.get("international_unity",1) - 2, 0)
            modified["economic_pressure"]   = min(base_features.get("economic_pressure",0) + 1, 3)
            modified["regime_change_risk"]  = min(base_features.get("regime_change_risk",0) + 1, 3)

        if any(w in text for w in ["hezbollah","houthi","proxy","militia","pmf","re-enter","reactivate"]):
            modified["proxy_active"]      = 1
            modified["missiles_fired"]    = min(base_features.get("missiles_fired",0) + 250, 1000)
            modified["casualties_total"]  = base_features.get("casualties_total",0) + 4
            modified["strait_blocked"]    = 1

        if any(w in text for w in ["protest","uprising","revolution","coup","collapse","regime","overthrow"]):
            modified["regime_change_risk"]      = min(base_features.get("regime_change_risk",0) + 2, 3)
            modified["domestic_pressure"]       = 3
            modified["economic_collapse_score"] = min(base_features.get("economic_collapse_score",0) + 1, 3)

        if any(w in text for w in ["strait","hormuz","blockade","oil","tanker","mine"]):
            modified["strait_blocked"]          = 1
            modified["oil_price_spike"]         = min(base_features.get("oil_price_spike",0) + 35, 150)
            modified["economic_pressure"]       = min(base_features.get("economic_pressure",0) + 1, 3)
            modified["economic_collapse_score"] = min(base_features.get("economic_collapse_score",0) + 1, 3)

        if any(w in text for w in ["cyber","hack","grid","infrastructure","blackout","bank"]):
            modified["economic_pressure"]       = min(base_features.get("economic_pressure",0) + 2, 3)
            modified["domestic_pressure"]       = min(base_features.get("domestic_pressure",0) + 2, 3)
            modified["economic_collapse_score"] = min(base_features.get("economic_collapse_score",0) + 1, 3)

        if any(w in text for w in ["assassin","kill","killed","dead","death","eliminated","liquidat"]):
            modified["leader_killed"]      = 1
            modified["regime_change_risk"] = min(base_features.get("regime_change_risk",0) + 2, 3)
            modified["domestic_pressure"]  = min(base_features.get("domestic_pressure",0) + 1, 3)

        if any(w in text for w in ["bomb","missile","strike","airstrike","attack","launch","barrage"]):
            modified["missiles_fired"]    = min(base_features.get("missiles_fired",0) + 200, 1000)
            modified["casualties_total"]  = base_features.get("casualties_total",0) + 3

        if any(w in text for w in ["deplet","run out","exhaust","no more missile","ammo"]):
            modified["missile_depletion_rate"] = 3
            modified["war_duration_cap"]       = min(base_features.get("war_duration_cap",0) + 2, 3)

        if any(w in text for w in ["economy","collapse","inflation","currency","rial","sanction"]):
            modified["economic_collapse_score"] = 3
            modified["domestic_pressure"]       = min(base_features.get("domestic_pressure",0) + 2, 3)
            modified["economic_pressure"]       = 3

        # Intensity multiplier
        mult_map = {"LOW":0.4, "MEDIUM":1.0, "HIGH":1.6, "EXTREME":2.8}
        key      = intensity.split("—")[0].strip().upper()
        mult     = mult_map.get(key, 1.0)

        # Apply multiplier to deltas only, clamp to valid ranges
        range_map = {
            "nuclear_risk":3, "regime_change_risk":3, "economic_pressure":3,
            "international_unity":3, "war_duration_cap":3, "domestic_pressure":3,
            "missile_depletion_rate":3, "economic_collapse_score":3
        }
        for key_f, max_val in range_map.items():
            if key_f in modified:
                delta          = modified[key_f] - base_features.get(key_f, 0)
                modified[key_f]= max(0, min(int(round(base_features.get(key_f,0) + delta * mult)), max_val))

        before = self.predict_scenario(base_features)
        after  = self.predict_scenario(modified)

        shifts = {}
        for oid in range(5):
            bp = before["probabilities"].get(oid, 0)
            ap = after["probabilities"].get(oid, 0)
            shifts[oid] = {
                "before": round(bp * 100, 1),
                "after":  round(ap * 100, 1),
                "delta":  round((ap - bp) * 100, 1),
                "label":  OUTCOME_LABELS[oid],
                "color":  OUTCOME_COLORS[oid],
            }

        return {
            "base_prediction":      before,
            "injected_prediction":  after,
            "modified_features":    modified,
            "probability_shifts":   shifts,
            "escalation_before":    self.predict_escalation_index(base_features),
            "escalation_after":     self.predict_escalation_index(modified),
            "new_predicted_label":  after["predicted_label"],
            "new_predicted_color":  after["predicted_color"],
        }

    # ── Helpers ───────────────────────────────────────────────────────────────

    def get_top_features(self, n=8) -> list:
        return sorted(self.feature_importances.items(),
                      key=lambda x: x[1], reverse=True)[:n]

    def get_model_stats(self) -> dict:
        return {
            "training_scenarios": self.training_size,
            "features":           len(FEATURE_COLUMNS),
            "rf_accuracy_mean":   round(self.cv_scores["random_forest"].mean()     * 100, 1),
            "rf_accuracy_std":    round(self.cv_scores["random_forest"].std()      * 100, 1),
            "gb_accuracy_mean":   round(self.cv_scores["gradient_boosting"].mean() * 100, 1),
            "gb_accuracy_std":    round(self.cv_scores["gradient_boosting"].std()  * 100, 1),
            "xgb_accuracy_mean":  round(self.cv_scores["xgboost"].mean()           * 100, 1),
            "xgb_accuracy_std":   round(self.cv_scores["xgboost"].std()            * 100, 1),
        }

    def _features_to_array(self, features: dict) -> np.ndarray:
        return np.array([[features.get(f, 0) for f in FEATURE_COLUMNS]])


# ── Singleton ─────────────────────────────────────────────────────────────────
_predictor_instance = None

def get_predictor() -> ConflictPredictor:
    global _predictor_instance
    if _predictor_instance is None:
        _predictor_instance = ConflictPredictor()
    return _predictor_instance


# ── Current war features — Day 18 ────────────────────────────────────────────
CURRENT_WAR_FEATURES = {
    "days_active":             18,
    "missiles_fired":          700,
    "casualties_total":        4.4,
    "oil_price_spike":         24,
    "strait_blocked":          1,
    "nuclear_risk":            3,
    "us_involved":             1,
    "proxy_active":            1,
    "regime_change_risk":      2,
    "economic_pressure":       2,
    "international_unity":     1,
    "military_balance":       -1,
    "war_duration_cap":        2,
    "domestic_pressure":       1,
    "ceasefire_talks_active":  0,
    "missile_depletion_rate":  2,
    "leader_killed":           1,
    "economic_collapse_score": 2,
}


if __name__ == "__main__":
    print("\nTraining CRISIS·INTEL — 3 model ensemble...")
    p     = ConflictPredictor()
    stats = p.get_model_stats()

    print(f"\n{'='*55}")
    print(f"MODEL PERFORMANCE (5-fold cross-validation)")
    print(f"{'='*55}")
    print(f"Training scenarios : {stats['training_scenarios']}")
    print(f"Features           : {stats['features']}")
    print(f"Random Forest CV   : {stats['rf_accuracy_mean']}% ± {stats['rf_accuracy_std']}%")
    print(f"Gradient Boosting  : {stats['gb_accuracy_mean']}% ± {stats['gb_accuracy_std']}%")
    print(f"XGBoost            : {stats['xgb_accuracy_mean']}% ± {stats['xgb_accuracy_std']}%")
    ensemble = round((stats['rf_accuracy_mean']*0.35 + stats['gb_accuracy_mean']*0.25 + stats['xgb_accuracy_mean']*0.40), 1)
    print(f"Ensemble (weighted): ~{ensemble}%")

    print(f"\n{'='*55}")
    print(f"TOP PREDICTIVE FEATURES")
    print(f"{'='*55}")
    for feat, imp in p.get_top_features(10):
        bar = "█" * int(imp * 120)
        print(f"  {feat:<28} {imp:.3f}  {bar}")

    print(f"\n{'='*55}")
    print(f"PREDICTION: 2026 IRAN-ISRAEL-USA (Day 18)")
    print(f"{'='*55}")
    result = p.predict_scenario(CURRENT_WAR_FEATURES)
    print(f"Most likely : {result['predicted_label']}")
    print(f"Confidence  : {result['confidence']*100:.1f}%")
    print(f"\nAll probabilities:")
    for oid, prob in sorted(result["probabilities"].items()):
        bar = "█" * int(prob * 50)
        print(f"  {OUTCOME_LABELS[oid]:<30} {prob*100:5.1f}%  {bar}")

    print(f"\nEscalation Index : {p.predict_escalation_index(CURRENT_WAR_FEATURES)}/100")

    print(f"\n{'='*55}")
    print(f"MODEL COMPARISON (RF vs GB vs XGB)")
    print(f"{'='*55}")
    for name, probs in [("Random Forest", result["rf_probs"]),
                         ("Gradient Boost", result["gb_probs"]),
                         ("XGBoost",        result["xgb_probs"])]:
        top = max(probs, key=probs.get)
        print(f"  {name:<16} → {OUTCOME_LABELS[top]} ({probs[top]*100:.1f}%)")