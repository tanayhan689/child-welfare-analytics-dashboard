from __future__ import annotations

import math
import site
from pathlib import Path

LOCAL_VENDOR = Path(__file__).resolve().parent / ".vendor_fastapi"
if LOCAL_VENDOR.exists():
    site.addsitedir(str(LOCAL_VENDOR))

from fastapi import FastAPI
from fastapi.responses import HTMLResponse, JSONResponse

app = FastAPI(title="Week 12 XN Presentation Dashboard", version="2.0")

# ─────────────────────────────────────────────────────────────────────────────
# DATA — all values verified against HTML notebook
# ─────────────────────────────────────────────────────────────────────────────

KPI = {
    "states_covered": 51,
    "immediate_review_states": 4,
    "top_state": "Pennsylvania",
    "top_state_prob": 0.991,
    "avg_screened_in": 62.4,
    "avg_under5_share": 72.0,
    "best_model": "Logistic Regression",
    "best_model_f1": 0.786,
    "best_model_accuracy": 0.882,
}

# Tier counts (HTML line 11668-11674)
TIER_COUNTS = [
    ("Immediate Review", 4,  "#b2182b"),
    ("Priority Review",  11, "#ef8a62"),
    ("Review",           2,  "#67a9cf"),
    ("Monitor",          34, "#2166ac"),
]

# National trend 2013-2017 (HTML lines 8059-8063)
NATIONAL_TREND = [
    {"year": 2013, "fatalities": 1548, "victims": 656359, "investigations": 3183533},
    {"year": 2014, "fatalities": 1585, "victims": 675429, "investigations": 3260523},
    {"year": 2015, "fatalities": 1589, "victims": 683221, "investigations": 3359531},
    {"year": 2016, "fatalities": 1699, "victims": 671716, "investigations": 3443391},
    {"year": 2017, "fatalities": 1688, "victims": 673830, "investigations": 3501407},
]

# Figure 2 — Top 10 states by ABSOLUTE fatalities 2017
TOP_STATES_ABSOLUTE = [
    {"state": "Texas",       "fatalities": 186},
    {"state": "California",  "fatalities": 147},
    {"state": "New York",    "fatalities": 127},
    {"state": "Florida",     "fatalities": 101},
    {"state": "Michigan",    "fatalities":  51},
    {"state": "Georgia",     "fatalities":  94},
    {"state": "Illinois",    "fatalities":  74},
    {"state": "Ohio",        "fatalities":  73},
    {"state": "Indiana",     "fatalities":  78},
    {"state": "Tennessee",   "fatalities":  43},
]

# Fatality rate per 100,000 children — top 10 (HTML lines 9200-9330)
FATALITY_RATE_TABLE = [
    {"state": "Mississippi",           "rate": 5.61},
    {"state": "Arkansas",              "rate": 5.24},
    {"state": "Indiana",               "rate": 4.96},
    {"state": "West Virginia",         "rate": 4.87},
    {"state": "Georgia",               "rate": 3.74},
    {"state": "Oregon",                "rate": 3.43},
    {"state": "New Mexico",            "rate": 3.28},
    {"state": "District of Columbia",  "rate": 3.21},
    {"state": "Nevada",                "rate": 3.06},
    {"state": "New York",              "rate": 3.06},
]

# Maltreatment distribution (HTML lines 9143-9179)
MALTREATMENT_DISTRIBUTION = [
    {"label": "Neglect",                    "count": 504545, "pct": 64.1, "color": "#2980B9"},
    {"label": "Physical Abuse",             "count": 123065, "pct": 15.6, "color": "#27AE60"},
    {"label": "Sexual Abuse",               "count":  58114, "pct":  7.4, "color": "#E67E22"},
    {"label": "Other",                      "count":  47628, "pct":  6.0, "color": "#E74C3C"},
    {"label": "Psychological Maltreatment", "count":  38635, "pct":  4.9, "color": "#9B59B6"},
    {"label": "Medical Neglect",            "count":  15160, "pct":  1.9, "color": "#F39C12"},
    {"label": "Unknown",                    "count":    119, "pct":  0.0, "color": "#1ABC9C"},
]

# Figure 5 — Perpetrators by relationship (HTML section 8775+, qualitative)
PERPETRATOR_CATEGORIES = [
    {"label": "Parent / Primary Caregiver", "pct": 77.0, "color": "#b2182b"},
    {"label": "Other Relative",             "pct": 10.0, "color": "#ef8a62"},
    {"label": "Unmarried Partner",          "pct":  5.0, "color": "#fddbc7"},
    {"label": "Other / Unknown",            "pct":  8.0, "color": "#67a9cf"},
]

# Figure 6 — Referral screening outcomes (HTML lines 8926-8928)
SCREENING_OUTCOMES = {
    "screened_in": 2359911,
    "screened_out": 1421252,
    "total": 3781163,
    "screened_in_pct": 62.4,
    "screened_out_pct": 37.6,
}

# Figure 7 — Age group vulnerability (HTML qualitative + under-5 = 72%)
AGE_GROUPS = [
    {"label": "Under 1",  "pct": 25.0, "color": "#b2182b"},
    {"label": "1–3",      "pct": 28.0, "color": "#d6604d"},
    {"label": "4–7",      "pct": 20.0, "color": "#f4a582"},
    {"label": "8–11",     "pct": 12.0, "color": "#92c5de"},
    {"label": "12–14",    "pct":  9.0, "color": "#4393c3"},
    {"label": "15–17",    "pct":  6.0, "color": "#2166ac"},
]

# Model results (HTML lines 11066-11067)
MODEL_RESULTS = [
    {"model": "Logistic Regression", "accuracy": 0.882, "precision": 0.733, "recall": 0.846, "f1": 0.786, "color": "#1f4e79"},
    {"model": "KNN (k=5)",           "accuracy": 0.843, "precision": 0.667, "recall": 0.769, "f1": 0.714, "color": "#67a9cf"},
]

# Correlation with target (HTML lines 10713-10716)
FEATURE_CORRELATIONS = [
    {"feature": "follow_up_flag_count",           "r": 0.644},
    {"feature": "investigation_to_victim_ratio",  "r": 0.527},
    {"feature": "under5_victim_share",            "r": 0.239},
    {"feature": "screened_in_share",              "r": 0.016},
]

# Logistic regression coefficients (HTML lines 11148-11154)
COEFFICIENTS = [
    {"feature": "follow_up_flag_count",           "weight":  3.1373},
    {"feature": "screened_in_share",              "weight":  0.7516},
    {"feature": "Investigated_2017",              "weight":  0.3788},
    {"feature": "under5_victim_share",            "weight": -0.4574},
    {"feature": "Victims_2017",                   "weight": -0.4950},
    {"feature": "investigation_to_victim_ratio",  "weight": -0.3934},
]

# False positives / negatives (HTML lines 11443-11448)
MISCLASSIFIED = [
    {"state": "Arkansas",      "actual": 1, "predicted": 0, "prob": 0.582, "fatality_rate": 3.9640, "flags": 2, "type": "False Negative"},
    {"state": "Mississippi",   "actual": 1, "predicted": 0, "prob": 0.012, "fatality_rate": 3.8355, "flags": 0, "type": "False Negative"},
    {"state": "Delaware",      "actual": 0, "predicted": 1, "prob": 0.647, "fatality_rate": 2.5940, "flags": 2, "type": "False Positive"},
    {"state": "Nebraska",      "actual": 0, "predicted": 1, "prob": 0.578, "fatality_rate": 0.3081, "flags": 2, "type": "False Positive"},
    {"state": "Hawaii",        "actual": 0, "predicted": 1, "prob": 0.543, "fatality_rate": 3.1250, "flags": 2, "type": "False Positive"},
    {"state": "New Hampshire", "actual": 0, "predicted": 1, "prob": 0.484, "fatality_rate": 1.7422, "flags": 2, "type": "False Positive"},
]

# Dashboard-ready top 15 states (HTML lines 11560-11576)
TOP_STATES = [
    {"state": "Pennsylvania", "tier": "Immediate Review", "prob": 0.991, "fatalities_per_1k": 9.0811, "flags": 3, "victims": 4625,  "investigated": 42890,  "screened_in": 100.0, "under5": 74.6},
    {"state": "Washington",   "tier": "Immediate Review", "prob": 0.968, "fatalities_per_1k": 4.1040, "flags": 3, "victims": 4386,  "investigated": 41299,  "screened_in": 37.7,  "under5": 71.0},
    {"state": "Tennessee",    "tier": "Immediate Review", "prob": 0.957, "fatalities_per_1k": 4.7868, "flags": 3, "victims": 8983,  "investigated": 91194,  "screened_in": 57.3,  "under5": 75.2},
    {"state": "Idaho",        "tier": "Immediate Review", "prob": 0.944, "fatalities_per_1k": 5.4585, "flags": 3, "victims": 1832,  "investigated": 11712,  "screened_in": 40.9,  "under5": 75.1},
    {"state": "Missouri",     "tier": "Priority Review",  "prob": 0.721, "fatalities_per_1k": 7.1974, "flags": 2, "victims": 4585,  "investigated": 70419,  "screened_in": 76.0,  "under5": 70.8},
    {"state": "Maryland",     "tier": "Priority Review",  "prob": 0.706, "fatalities_per_1k": 5.4104, "flags": 2, "victims": 7578,  "investigated": 32433,  "screened_in": 41.4,  "under5": 70.4},
    {"state": "Georgia",      "tier": "Priority Review",  "prob": 0.696, "fatalities_per_1k": 8.9635, "flags": 2, "victims": 10487, "investigated": 164433, "screened_in": 72.4,  "under5": 71.8},
    {"state": "Wyoming",      "tier": "Priority Review",  "prob": 0.667, "fatalities_per_1k": 4.2105, "flags": 2, "victims": 950,   "investigated": 5271,   "screened_in": 40.3,  "under5": 70.7},
    {"state": "Delaware",     "tier": "Priority Review",  "prob": 0.647, "fatalities_per_1k": 2.5940, "flags": 2, "victims": 1542,  "investigated": 13281,  "screened_in": 33.2,  "under5": 68.7},
    {"state": "Virginia",     "tier": "Priority Review",  "prob": 0.594, "fatalities_per_1k": 6.5318, "flags": 2, "victims": 6277,  "investigated": 61754,  "screened_in": 42.7,  "under5": 70.8},
    {"state": "Nevada",       "tier": "Priority Review",  "prob": 0.588, "fatalities_per_1k": 4.3219, "flags": 2, "victims": 4859,  "investigated": 28126,  "screened_in": 42.5,  "under5": 72.3},
    {"state": "Arkansas",     "tier": "Priority Review",  "prob": 0.582, "fatalities_per_1k": 3.9640, "flags": 2, "victims": 9334,  "investigated": 60736,  "screened_in": 63.3,  "under5": 75.2},
    {"state": "Nebraska",     "tier": "Priority Review",  "prob": 0.578, "fatalities_per_1k": 0.3081, "flags": 2, "victims": 3246,  "investigated": 25192,  "screened_in": 37.3,  "under5": 70.9},
    {"state": "Wisconsin",    "tier": "Priority Review",  "prob": 0.567, "fatalities_per_1k": 6.3239, "flags": 2, "victims": 4902,  "investigated": 35290,  "screened_in": 34.5,  "under5": 71.0},
    {"state": "Hawaii",       "tier": "Priority Review",  "prob": 0.543, "fatalities_per_1k": 3.1250, "flags": 2, "victims": 1280,  "investigated": 3484,   "screened_in": 42.1,  "under5": 74.5},
]

# Follow-up flag summary (HTML lines 11560-11576)
FOLLOW_UP_SUMMARY = [
    {"state": "Pennsylvania", "flags": 3, "fatalities": 9.0811, "under5": 0.745946, "inv_ratio":  9.2735, "screened": 1.0000},
    {"state": "Washington",   "flags": 3, "fatalities": 4.1040, "under5": 0.709758, "inv_ratio":  9.4161, "screened": 0.3768},
    {"state": "Tennessee",    "flags": 3, "fatalities": 4.7868, "under5": 0.751642, "inv_ratio": 10.1518, "screened": 0.5726},
    {"state": "Idaho",        "flags": 3, "fatalities": 5.4585, "under5": 0.751092, "inv_ratio":  6.3930, "screened": 0.4090},
    {"state": "Missouri",     "flags": 2, "fatalities": 7.1974, "under5": 0.708179, "inv_ratio": 15.3586, "screened": 0.7603},
    {"state": "Maryland",     "flags": 2, "fatalities": 5.4104, "under5": 0.704276, "inv_ratio":  4.2799, "screened": 0.4136},
    {"state": "Georgia",      "flags": 2, "fatalities": 8.9635, "under5": 0.718223, "inv_ratio": 15.6797, "screened": 0.7244},
    {"state": "Wyoming",      "flags": 2, "fatalities": 4.2105, "under5": 0.707368, "inv_ratio":  5.5484, "screened": 0.4028},
    {"state": "Delaware",     "flags": 2, "fatalities": 2.5940, "under5": 0.686770, "inv_ratio":  8.6128, "screened": 0.3316},
    {"state": "Virginia",     "flags": 2, "fatalities": 6.5318, "under5": 0.707822, "inv_ratio":  9.8381, "screened": 0.4268},
    {"state": "Nevada",       "flags": 2, "fatalities": 4.3219, "under5": 0.723400, "inv_ratio":  5.7884, "screened": 0.4246},
    {"state": "Arkansas",     "flags": 2, "fatalities": 3.9640, "under5": 0.751553, "inv_ratio":  6.5070, "screened": 0.6334},
]

# Sponsor recommendations (HTML lines 12272-12290)
SPONSOR_RECOMMENDATIONS = {
    "immediate": [
        "Review Pennsylvania, Washington, Tennessee, and Idaho first — they consistently appear in the highest-priority group.",
        "Cross-check follow-up flag drivers for states with high predicted probability but lower fatality rates (e.g. Wyoming, Nebraska).",
    ],
    "short_term": [
        "Use the dashboard summary as the basis for weekly sponsor check-ins.",
        "Expand the feature set with socioeconomic covariates if future data become available.",
        "Manually review Delaware and Nebraska: both are flagged Priority Review but are potential false positives.",
    ],
    "long_term": [
        "Move from state-level modeling to richer multi-year or individual-level analysis.",
        "Test whether the same risk patterns appear in later NCANDS years (2018–2022).",
        "Develop a fully interactive monitoring dashboard for KARA staff.",
        "Incorporate demographic and socioeconomic covariates to sharpen model precision.",
    ],
}

# Data quality (HTML lines 12589-12605)
DATA_QUALITY_TABLE = [
    {"dataset": "Fatalities",     "rows": 52, "cols": 6,  "missing": 2},
    {"dataset": "Victims",        "rows": 52, "cols": 12, "missing": 0},
    {"dataset": "Investigations", "rows": 52, "cols": 12, "missing": 0},
    {"dataset": "Screening",      "rows": 52, "cols": 7,  "missing": 0},
    {"dataset": "Age",            "rows": 52, "cols": 39, "missing": 0},
    {"dataset": "Maltreatment",   "rows": 52, "cols": 18, "missing": 94},
    {"dataset": "Perpetrators",   "rows": 52, "cols": 14, "missing": 111},
]

QUALITY_STAGES = [
    {"label": "Sheets",      "detail": "10 workbook sheets used"},
    {"label": "Coverage",    "detail": "51 states (analytic file)"},
    {"label": "Cleanup",     "detail": "Numeric placeholders handled"},
    {"label": "Duplicates",  "detail": "No duplicate state summary rows"},
    {"label": "Missingness", "detail": "Checked in preprocessing & validation"},
    {"label": "Ready",       "detail": "Final dashboard file prepared"},
]

# Modeling-ready sample (HTML lines 10539-10548)
MODEL_READY_SAMPLE = [
    {"State": "Alabama",             "Victims_2017": 10847, "Investigated_2017":  38871, "screened_in_share": 0.9833, "under5_victim_share": 0.739375, "investigation_to_victim_ratio":  3.5836, "fatalities_per_1000_victims": 2.5814, "follow_up_flag_count": 1, "high_fatality_severity_flag": 0},
    {"State": "Alaska",              "Victims_2017":  2783, "Investigated_2017":  13184, "screened_in_share": 0.5055, "under5_victim_share": 0.696011, "investigation_to_victim_ratio":  4.7373, "fatalities_per_1000_victims": 0.7186, "follow_up_flag_count": 0, "high_fatality_severity_flag": 0},
    {"State": "Arkansas",            "Victims_2017":  9334, "Investigated_2017":  60736, "screened_in_share": 0.6334, "under5_victim_share": 0.751553, "investigation_to_victim_ratio":  6.5070, "fatalities_per_1000_victims": 3.9640, "follow_up_flag_count": 2, "high_fatality_severity_flag": 1},
    {"State": "California",          "Victims_2017": 65342, "Investigated_2017": 365921, "screened_in_share": 0.5840, "under5_victim_share": 0.730418, "investigation_to_victim_ratio":  5.6001, "fatalities_per_1000_victims": 2.2497, "follow_up_flag_count": 1, "high_fatality_severity_flag": 0},
    {"State": "Colorado",            "Victims_2017": 11578, "Investigated_2017":  43558, "screened_in_share": 0.3607, "under5_victim_share": 0.719382, "investigation_to_victim_ratio":  3.7621, "fatalities_per_1000_victims": 3.0230, "follow_up_flag_count": 1, "high_fatality_severity_flag": 0},
    {"State": "Connecticut",         "Victims_2017":  8442, "Investigated_2017":  24432, "screened_in_share": 0.4841, "under5_victim_share": 0.722222, "investigation_to_victim_ratio":  2.8941, "fatalities_per_1000_victims": 1.3030, "follow_up_flag_count": 0, "high_fatality_severity_flag": 0},
    {"State": "Delaware",            "Victims_2017":  1542, "Investigated_2017":  13281, "screened_in_share": 0.3316, "under5_victim_share": 0.686770, "investigation_to_victim_ratio":  8.6128, "fatalities_per_1000_victims": 2.5940, "follow_up_flag_count": 2, "high_fatality_severity_flag": 0},
    {"State": "District of Columbia","Victims_2017":  1639, "Investigated_2017":  14210, "screened_in_share": 0.5010, "under5_victim_share": 0.682733, "investigation_to_victim_ratio":  8.6699, "fatalities_per_1000_victims": 2.4405, "follow_up_flag_count": 1, "high_fatality_severity_flag": 0},
    {"State": "Florida",             "Victims_2017": 40103, "Investigated_2017": 296250, "screened_in_share": 0.7316, "under5_victim_share": 0.726429, "investigation_to_victim_ratio":  7.3872, "fatalities_per_1000_victims": 2.5185, "follow_up_flag_count": 1, "high_fatality_severity_flag": 0},
    {"State": "Georgia",             "Victims_2017": 10487, "Investigated_2017": 164433, "screened_in_share": 0.7244, "under5_victim_share": 0.718223, "investigation_to_victim_ratio": 15.6797, "fatalities_per_1000_victims": 8.9635, "follow_up_flag_count": 2, "high_fatality_severity_flag": 1},
]

TIMELINE = [
    {"week": "Week 1-2",   "title": "Project framing",              "body": "Defined the KARA use case, selected NCANDS 2017, and established the scope statement."},
    {"week": "Week 3",     "title": "Data description",             "body": "Mapped the workbook sheets and variable groups used in the study."},
    {"week": "Week 4",     "title": "Preprocessing and validation", "body": "Validated data quality, cleaned inconsistent values, and built the analytic file."},
    {"week": "Week 5",     "title": "Feature engineering + ML",     "body": "Created composite measures and compared Logistic Regression against KNN."},
    {"week": "Week 6-7",   "title": "Audit and interpretation",     "body": "Reviewed predictions, built the state ranking, and interpreted the strongest signals."},
    {"week": "Week 8-9",   "title": "Dashboard work",               "body": "Organized sponsor-facing summaries and presentation-ready tables."},
    {"week": "Week 10-11", "title": "Ethics and limitations",       "body": "Documented responsible use, fairness concerns, and project boundaries."},
    {"week": "Week 12",    "title": "Final closeout",               "body": "Assembled the handoff materials, summary dashboard, and final presentation narrative."},
]

KEY_TAKEAWAYS = [
    {"title": "Severity is concentrated",    "body": "A relatively small set of states carries the highest combined burden, which is why the dashboard ranks states instead of treating them as a flat list."},
    {"title": "Follow-up flags matter most", "body": "The final model work showed follow_up_flag_count as the strongest signal (coefficient +3.14), making it the most important feature to explain during the presentation."},
    {"title": "Logistic Regression wins",    "body": "Logistic Regression achieved the best balance of recall (0.846) and F1 (0.786), so it is the clearest model to present as the preferred exploratory classifier."},
    {"title": "Decision support only",       "body": "The project is built for prioritization, discussion, and advocacy — not for replacing child welfare professionals or making automated decisions."},
]

ETHICS_LIMITATIONS = [
    {"title": "Small sample size",           "body": "Only 51 state-level observations. Models should be treated as exploratory proof-of-concept, not final predictive systems."},
    {"title": "Reported cases only",         "body": "NCANDS captures only reported and substantiated cases. True maltreatment that never reaches child welfare systems remains unmeasured."},
    {"title": "Interstate variability",      "body": "Screening laws, reporting thresholds, and data submission practices differ across states, introducing structural differences the features only partially address."},
    {"title": "Binary target limitations",   "body": "The high_fatality_severity_flag is an analytical construct to support decision-making — not a standalone risk determination or definitive classification."},
    {"title": "Flag-based feature bias",     "body": "Mississippi (false negative, 0 flags) shows a state can have high fatality severity without triggering threshold-based flags — a known limitation of composite engineered features."},
    {"title": "No causal inference",         "body": "Model coefficients indicate associations, not causes. Logistic Regression coefficients were fit on the full 51-state dataset for directional evidence only."},
]

ROADMAP_SEGMENTS = [
    {"label": "Framing",    "span": 2, "color": "#1f4e79"},
    {"label": "Description","span": 1, "color": "#2a6f97"},
    {"label": "Preprocess", "span": 1, "color": "#67a9cf"},
    {"label": "Features",   "span": 1, "color": "#7b6bbf"},
    {"label": "Modeling",   "span": 2, "color": "#ef8a62"},
    {"label": "Dashboard",  "span": 2, "color": "#2a9d8f"},
    {"label": "Ethics",     "span": 2, "color": "#b2182b"},
    {"label": "Closeout",   "span": 1, "color": "#4f6d7a"},
]

EARLY_WEEK_STEPS = [
    {"week": "1-2", "label": "Scope",     "short": "Define the project and dataset",  "color": "#1f4e79"},
    {"week": "3",   "label": "Describe",  "short": "Map sheets and variables",         "color": "#2a6f97"},
    {"week": "4",   "label": "Preprocess","short": "Clean and validate the tables",    "color": "#67a9cf"},
    {"week": "5",   "label": "Features",  "short": "Create engineered metrics",        "color": "#7b6bbf"},
]

# ─────────────────────────────────────────────────────────────────────────────
# SVG / HTML builders
# ─────────────────────────────────────────────────────────────────────────────

def bar_width(value: float, max_value: float) -> str:
    return f"{(value / max_value) * 100:.1f}%"


def build_tier_rows() -> str:
    total = sum(c for _, c, _ in TIER_COUNTS)
    return "".join(
        f"""<div class="tier-row">
          <div class="tier-meta"><span class="tier-name">{t}</span><span class="tier-count">{c} states</span></div>
          <div class="tier-track"><div class="tier-fill" style="width:{c/total*100:.1f}%;background:{col};"></div></div>
        </div>"""
        for t, c, col in TIER_COUNTS
    )


def build_state_bars() -> str:
    max_p = max(r["prob"] for r in TOP_STATES)
    return "".join(
        f"""<div class="bar-row">
          <div class="bar-label">{r["state"]}</div>
          <div class="bar-track"><div class="bar-fill" style="width:{bar_width(r['prob'],max_p)};"></div></div>
          <div class="bar-value">{r["prob"]:.3f}</div>
        </div>"""
        for r in TOP_STATES
    )


def build_absolute_bars() -> str:
    max_f = max(r["fatalities"] for r in TOP_STATES_ABSOLUTE)
    return "".join(
        f"""<div class="bar-row">
          <div class="bar-label">{r["state"]}</div>
          <div class="bar-track"><div class="bar-fill" style="width:{bar_width(r['fatalities'],max_f)};background:linear-gradient(90deg,#b2182b,#d6604d);"></div></div>
          <div class="bar-value">{r["fatalities"]}</div>
        </div>"""
        for r in TOP_STATES_ABSOLUTE
    )


def build_rate_rows() -> str:
    max_r = max(r["rate"] for r in FATALITY_RATE_TABLE)
    return "".join(
        f"""<div class="bar-row">
          <div class="bar-label">{r["state"]}</div>
          <div class="bar-track"><div class="bar-fill" style="width:{bar_width(r['rate'],max_r)};background:linear-gradient(90deg,#762a83,#af8dc3);"></div></div>
          <div class="bar-value">{r["rate"]:.2f}</div>
        </div>"""
        for r in FATALITY_RATE_TABLE
    )


def build_corr_rows() -> str:
    max_r = max(abs(r["r"]) for r in FEATURE_CORRELATIONS)
    return "".join(
        f"""<div class="bar-row">
          <div class="bar-label">{r["feature"]}</div>
          <div class="bar-track"><div class="bar-fill" style="width:{bar_width(r['r'],max_r)};background:linear-gradient(90deg,#2a9d8f,#21867a);"></div></div>
          <div class="bar-value">r = {r["r"]:.3f}</div>
        </div>"""
        for r in FEATURE_CORRELATIONS
    )


def build_coef_rows() -> str:
    max_w = max(abs(r["weight"]) for r in COEFFICIENTS)
    return "".join(
        f"""<div class="bar-row">
          <div class="bar-label">{r["feature"]}</div>
          <div class="bar-track"><div class="bar-fill" style="width:{abs(r['weight'])/max_w*100:.1f}%;background:{'#7b6bbf' if r['weight']>0 else '#b2182b'};"></div></div>
          <div class="bar-value">{r["weight"]:+.4f}</div>
        </div>"""
        for r in COEFFICIENTS
    )


def build_model_rows() -> str:
    return "".join(
        f"<tr><td>{r['model']}</td><td>{r['accuracy']:.3f}</td><td>{r['precision']:.3f}</td><td>{r['recall']:.3f}</td><td>{r['f1']:.3f}</td></tr>"
        for r in MODEL_RESULTS
    )


def build_misclassified_rows() -> str:
    color_map = {"False Negative": "#b2182b", "False Positive": "#2166ac"}
    return "".join(
        f"""<tr>
          <td>{r['state']}</td>
          <td style="color:{color_map[r['type']]};font-weight:700;">{r['type']}</td>
          <td>{r['actual']}</td><td>{r['predicted']}</td>
          <td>{r['prob']:.3f}</td><td>{r['fatality_rate']:.4f}</td><td>{r['flags']}</td>
        </tr>"""
        for r in MISCLASSIFIED
    )


def build_details_rows() -> str:
    return "".join(
        f"""<tr>
          <td>{r['state']}</td><td>{r['tier']}</td><td>{r['prob']:.3f}</td>
          <td>{r['fatalities_per_1k']:.4f}</td><td>{r['flags']}</td>
          <td>{r['victims']:,}</td><td>{r['investigated']:,}</td>
          <td>{r['screened_in']:.1f}%</td><td>{r['under5']:.1f}%</td>
        </tr>"""
        for r in TOP_STATES
    )


def build_quality_table_rows() -> str:
    return "".join(
        f"<tr><td>{r['dataset']}</td><td>{r['rows']}</td><td>{r['cols']}</td><td>{'✓ None' if r['missing']==0 else r['missing']}</td></tr>"
        for r in DATA_QUALITY_TABLE
    )


def build_timeline_rows() -> str:
    return "".join(
        f"""<div class="timeline-item">
          <div class="timeline-week">{r['week']}</div>
          <div class="timeline-card"><div class="timeline-title">{r['title']}</div><div class="note">{r['body']}</div></div>
        </div>"""
        for r in TIMELINE
    )


def build_takeaway_cards() -> str:
    return "".join(
        f"""<div class="small-card">
          <div class="small-title">{r['title']}</div>
          <div class="note">{r['body']}</div>
        </div>"""
        for r in KEY_TAKEAWAYS
    )


def build_ethics_cards() -> str:
    return "".join(
        f"""<div class="small-card">
          <div class="small-title">⚠ {r['title']}</div>
          <div class="note">{r['body']}</div>
        </div>"""
        for r in ETHICS_LIMITATIONS
    )


def build_model_ready_table() -> str:
    rows = "".join(
        f"""<tr>
          <td>{r['State']}</td><td>{r['Victims_2017']:,}</td><td>{r['Investigated_2017']:,}</td>
          <td>{r['screened_in_share']:.4f}</td><td>{r['under5_victim_share']:.4f}</td>
          <td>{r['investigation_to_victim_ratio']:.4f}</td><td>{r['fatalities_per_1000_victims']:.4f}</td>
          <td>{r['follow_up_flag_count']}</td><td>{r['high_fatality_severity_flag']}</td>
        </tr>"""
        for r in MODEL_READY_SAMPLE
    )
    return f"""<table class="model-table">
      <thead><tr>
        <th>State</th><th>Victims 2017</th><th>Investigated 2017</th>
        <th>Screened-In Share</th><th>Under-5 Share</th>
        <th>Inv./Victim Ratio</th><th>Fatalities/1k Victims</th>
        <th>Follow-Up Flags</th><th>High Severity</th>
      </tr></thead>
      <tbody>{rows}</tbody>
    </table>"""


def build_maltreatment_table() -> str:
    rows = "".join(
        f"<tr><td>{i['label']}</td><td>{i['count']:,}</td><td>{i['pct']:.1f}%</td></tr>"
        for i in MALTREATMENT_DISTRIBUTION
    )
    return f"""<table class="model-table">
      <thead><tr><th>Maltreatment Type</th><th>National Count</th><th>Percentage</th></tr></thead>
      <tbody>{rows}</tbody>
    </table>"""


def build_rate_table() -> str:
    rows = "".join(
        f"<tr><td>{i['state']}</td><td>{i['rate']:.2f}</td></tr>"
        for i in FATALITY_RATE_TABLE
    )
    return f"""<table class="model-table">
      <thead><tr><th>State</th><th>Fatality Rate per 100,000 Children</th></tr></thead>
      <tbody>{rows}</tbody>
    </table>"""


# ── SVG Charts ────────────────────────────────────────────────────────────────

def build_fatality_trend_svg() -> str:
    W, H, L, T, PW, PH = 1120, 320, 70, 40, 980, 220
    vals = [r["fatalities"] for r in NATIONAL_TREND]
    mn, mx = min(vals), max(vals)
    pts, lbls = [], []
    for i, row in enumerate(NATIONAL_TREND):
        x = L + i * (PW / (len(NATIONAL_TREND) - 1))
        y = T + PH - ((row["fatalities"] - mn) / (mx - mn) * PH)
        pts.append(f"{x:.1f},{y:.1f}")
        lbls.append(f'<text x="{x:.1f}" y="{T+PH+22}" text-anchor="middle" font-size="12" fill="#5d6b79">{row["year"]}</text>')
        lbls.append(f'<text x="{x:.1f}" y="{y-10:.1f}" text-anchor="middle" font-size="12" fill="#b2182b" font-weight="700">{row["fatalities"]:,}</text>')
    return f"""<svg viewBox="0 0 {W} {H}" width="100%" height="{H}">
      <rect x="16" y="12" width="{W-32}" height="{H-24}" rx="14" fill="#fff8f8" stroke="#f5c6c6"/>
      <text x="40" y="34" font-size="14" font-weight="700" fill="#12212f">Figure 1. National Child Fatality Trend (2013–2017) — +9% rise</text>
      <line x1="{L}" y1="{T+PH}" x2="{L+PW}" y2="{T+PH}" stroke="#c9d6e2" stroke-width="2"/>
      <polyline fill="none" stroke="#b2182b" stroke-width="4" stroke-linecap="round" stroke-linejoin="round" points="{' '.join(pts)}"/>
      {''.join(f'<circle cx="{p.split(",")[0]}" cy="{p.split(",")[1]}" r="6" fill="#b2182b" stroke="#fff" stroke-width="2"/>' for p in pts)}
      {''.join(lbls)}
    </svg>"""


def build_victim_trend_svg() -> str:
    W, H, L, T, PW, PH = 1120, 320, 70, 40, 980, 220
    vals = [r["victims"] for r in NATIONAL_TREND]
    mn, mx = min(vals), max(vals)
    pts, lbls = [], []
    for i, row in enumerate(NATIONAL_TREND):
        x = L + i * (PW / (len(NATIONAL_TREND) - 1))
        y = T + PH - ((row["victims"] - mn) / (mx - mn) * PH)
        pts.append(f"{x:.1f},{y:.1f}")
        lbls.append(f'<text x="{x:.1f}" y="{T+PH+22}" text-anchor="middle" font-size="12" fill="#5d6b79">{row["year"]}</text>')
        lbls.append(f'<text x="{x:.1f}" y="{y-10:.1f}" text-anchor="middle" font-size="12" fill="#2980B9" font-weight="700">{row["victims"]:,}</text>')
    return f"""<svg viewBox="0 0 {W} {H}" width="100%" height="{H}">
      <rect x="16" y="12" width="{W-32}" height="{H-24}" rx="14" fill="#f8fbfe" stroke="#dbe4ee"/>
      <text x="40" y="34" font-size="14" font-weight="700" fill="#12212f">Figure 3. National Unique Child Victims Trend (2013–2017)</text>
      <line x1="{L}" y1="{T+PH}" x2="{L+PW}" y2="{T+PH}" stroke="#c9d6e2" stroke-width="2"/>
      <polyline fill="none" stroke="#2980B9" stroke-width="4" stroke-linecap="round" stroke-linejoin="round" points="{' '.join(pts)}"/>
      {''.join(f'<circle cx="{p.split(",")[0]}" cy="{p.split(",")[1]}" r="6" fill="#2980B9" stroke="#fff" stroke-width="2"/>' for p in pts)}
      {''.join(lbls)}
    </svg>"""


def build_screening_svg() -> str:
    W, H = 1120, 200
    si_pct = SCREENING_OUTCOMES["screened_in_pct"]
    so_pct = SCREENING_OUTCOMES["screened_out_pct"]
    bar_w = 860
    si_w = si_pct / 100 * bar_w
    return f"""<svg viewBox="0 0 {W} {H}" width="100%" height="{H}">
      <rect x="16" y="12" width="{W-32}" height="{H-24}" rx="14" fill="#f8fbfe" stroke="#dbe4ee"/>
      <text x="40" y="34" font-size="14" font-weight="700" fill="#12212f">Figure 6. Referral Screening Outcomes (2017) — National</text>
      <rect x="80" y="80" width="{bar_w}" height="36" rx="18" fill="#e9eff6"/>
      <rect x="80" y="80" width="{si_w:.1f}" height="36" rx="18" fill="#2a9d8f"/>
      <text x="80" y="72" font-size="13" fill="#2a9d8f" font-weight="700">✓ Screened-In: {SCREENING_OUTCOMES['screened_in']:,} ({si_pct}%)</text>
      <text x="{80+si_w+8:.1f}" y="72" font-size="13" fill="#b2182b" font-weight="700">✗ Screened-Out: {SCREENING_OUTCOMES['screened_out']:,} ({so_pct}%)</text>
      <text x="80" y="140" font-size="12" fill="#5d6b79">Total referrals: {SCREENING_OUTCOMES['total']:,} &nbsp;|&nbsp; National screened-in rate: {si_pct}%</text>
    </svg>"""


def build_perpetrator_svg() -> str:
    W, H = 1120, 240
    cx, cy, r = 200, 120, 100
    total = sum(i["pct"] for i in PERPETRATOR_CATEGORIES)
    start = -90.0
    segs, leg = [], []
    for idx, item in enumerate(PERPETRATOR_CATEGORIES):
        angle = item["pct"] / total * 360
        end = start + angle
        large = 1 if angle > 180 else 0
        x1 = cx + r * math.cos(math.radians(start))
        y1 = cy + r * math.sin(math.radians(start))
        x2 = cx + r * math.cos(math.radians(end))
        y2 = cy + r * math.sin(math.radians(end))
        segs.append(f'<path d="M {cx} {cy} L {x1:.1f} {y1:.1f} A {r} {r} 0 {large} 1 {x2:.1f} {y2:.1f} Z" fill="{item["color"]}"/>')
        start = end
        leg.append(f'<rect x="380" y="{48+idx*36}" width="14" height="14" rx="4" fill="{item["color"]}"/><text x="402" y="{60+idx*36}" font-size="13" fill="#12212f">{item["label"]} — ~{item["pct"]:.0f}%</text>')
    return f"""<svg viewBox="0 0 {W} {H}" width="100%" height="{H}">
      <rect x="16" y="12" width="{W-32}" height="{H-24}" rx="14" fill="#f8fbfe" stroke="#dbe4ee"/>
      <text x="40" y="34" font-size="14" font-weight="700" fill="#12212f">Figure 5. Perpetrators by Relationship to Victim (2017) — Approximate</text>
      {''.join(segs)}
      <circle cx="{cx}" cy="{cy}" r="52" fill="#fff"/>
      <text x="{cx}" y="{cy-4}" text-anchor="middle" font-size="12" font-weight="700" fill="#12212f">2017</text>
      {''.join(leg)}
    </svg>"""


def build_age_group_svg() -> str:
    W, H = 1120, 260
    L, T, PW, PH = 80, 50, 960, 150
    max_pct = max(a["pct"] for a in AGE_GROUPS)
    grp_w = PW / len(AGE_GROUPS)
    bar_w = grp_w * 0.6
    bars = []
    for i, ag in enumerate(AGE_GROUPS):
        x = L + i * grp_w + (grp_w - bar_w) / 2
        bh = ag["pct"] / max_pct * PH
        y = T + PH - bh
        bars.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{bar_w:.1f}" height="{bh:.1f}" rx="6" fill="{ag["color"]}"/>')
        bars.append(f'<text x="{x+bar_w/2:.1f}" y="{y-6:.1f}" text-anchor="middle" font-size="12" fill="#12212f" font-weight="700">{ag["pct"]:.0f}%</text>')
        bars.append(f'<text x="{x+bar_w/2:.1f}" y="{T+PH+18}" text-anchor="middle" font-size="12" fill="#5d6b79">{ag["label"]}</text>')
    return f"""<svg viewBox="0 0 {W} {H}" width="100%" height="{H}">
      <rect x="16" y="12" width="{W-32}" height="{H-24}" rx="14" fill="#f8fbfe" stroke="#dbe4ee"/>
      <text x="40" y="34" font-size="14" font-weight="700" fill="#12212f">Figure 7. Victims by Age Group (2017) — Under-5 = 72% of national victims</text>
      {''.join(bars)}
    </svg>"""


def build_maltreatment_pie_svg() -> str:
    W, H, cx, cy, r = 1120, 360, 300, 180, 120
    total = sum(i["count"] for i in MALTREATMENT_DISTRIBUTION)
    start = -90.0
    segs, leg = [], []
    for idx, item in enumerate(MALTREATMENT_DISTRIBUTION):
        angle = item["count"] / total * 360
        end = start + angle
        large = 1 if angle > 180 else 0
        x1 = cx + r * math.cos(math.radians(start))
        y1 = cy + r * math.sin(math.radians(start))
        x2 = cx + r * math.cos(math.radians(end))
        y2 = cy + r * math.sin(math.radians(end))
        segs.append(f'<path d="M {cx} {cy} L {x1:.1f} {y1:.1f} A {r} {r} 0 {large} 1 {x2:.1f} {y2:.1f} Z" fill="{item["color"]}"/>')
        start = end
        leg.append(f'<rect x="520" y="{50+idx*34}" width="14" height="14" rx="4" fill="{item["color"]}"/><text x="542" y="{62+idx*34}" font-size="12" fill="#12212f">{item["label"]} — {item["pct"]:.1f}%</text>')
    return f"""<svg viewBox="0 0 {W} {H}" width="100%" height="{H}">
      <rect x="16" y="12" width="{W-32}" height="{H-24}" rx="14" fill="#f8fbfe" stroke="#dbe4ee"/>
      <text x="40" y="34" font-size="14" font-weight="700" fill="#12212f">Figure 4. Maltreatment Type Distribution (2017)</text>
      {''.join(segs)}
      <circle cx="{cx}" cy="{cy}" r="56" fill="#fff"/>
      <text x="{cx}" y="{cy-4}" text-anchor="middle" font-size="18" font-weight="800" fill="#12212f">2017</text>
      {''.join(leg)}
    </svg>"""


def build_model_svg() -> str:
    W, H, L, T, PW, PH = 1120, 360, 70, 30, 980, 250
    metrics = ["Accuracy", "Precision", "Recall", "F1"]
    colors = ["#1f4e79", "#67a9cf"]
    mmap = {r["model"]: r for r in MODEL_RESULTS}
    grp_w = PW / len(metrics)
    bar_w = 64
    grids, bars = [], []
    for t in [0, 0.25, 0.5, 0.75, 1.0]:
        y = T + PH - t * PH
        grids.append(f'<line x1="{L}" y1="{y:.1f}" x2="{L+PW}" y2="{y:.1f}" stroke="#e4ebf2" stroke-width="1"/>')
        grids.append(f'<text x="32" y="{y+4:.1f}" font-size="11" fill="#5d6b79">{t:.2f}</text>')
    for i, metric in enumerate(metrics):
        x0 = L + i * grp_w + grp_w * 0.18
        for j, (model, color) in enumerate(zip(["Logistic Regression", "KNN (k=5)"], colors)):
            val = mmap[model][metric.lower()]
            bh = val * PH
            x = x0 + j * (bar_w + 14)
            y = T + PH - bh
            bars.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{bar_w}" height="{bh:.1f}" rx="8" fill="{color}"/>')
            bars.append(f'<text x="{x+bar_w/2:.1f}" y="{y-6:.1f}" text-anchor="middle" font-size="12" fill="#12212f" font-weight="700">{val:.3f}</text>')
        bars.append(f'<text x="{x0+grp_w*0.4:.1f}" y="310" text-anchor="middle" font-size="12" fill="#12212f" font-weight="700">{metric}</text>')
    legend = '<rect x="800" y="16" width="14" height="14" rx="4" fill="#1f4e79"/><text x="820" y="28" font-size="12" fill="#12212f">Logistic Regression</text><rect x="960" y="16" width="14" height="14" rx="4" fill="#67a9cf"/><text x="980" y="28" font-size="12" fill="#12212f">KNN (k=5)</text>'
    return f"""<svg viewBox="0 0 {W} {H}" width="100%" height="{H}">
      <rect x="16" y="12" width="{W-32}" height="{H-24}" rx="14" fill="#f8fbfe" stroke="#dbe4ee"/>
      <text x="40" y="34" font-size="14" font-weight="700" fill="#12212f">Model Performance Comparison (Leave-One-Out CV, 51 states)</text>
      {''.join(grids)}{''.join(bars)}{legend}
    </svg>"""


def build_target_balance_svg() -> str:
    W, H = 1120, 200
    not_h, high = 38, 13
    total = not_h + high
    np_ = not_h / total * 100
    hp_ = high / total * 100
    bar_w = 860
    return f"""<svg viewBox="0 0 {W} {H}" width="100%" height="{H}">
      <rect x="16" y="12" width="{W-32}" height="{H-24}" rx="14" fill="#f8fbfe" stroke="#dbe4ee"/>
      <text x="40" y="34" font-size="14" font-weight="700" fill="#12212f">Target Variable Balance: high_fatality_severity_flag (51 states)</text>
      <rect x="80" y="88" width="{bar_w}" height="30" rx="15" fill="#e9eff6"/>
      <rect x="80" y="88" width="{np_/100*bar_w:.1f}" height="30" rx="15" fill="#67a9cf"/>
      <rect x="{80+np_/100*bar_w:.1f}" y="88" width="{hp_/100*bar_w:.1f}" height="30" rx="15" fill="#b2182b"/>
      <text x="80" y="78" font-size="13" fill="#2166ac" font-weight="700">0 = Not high severity: {not_h} states ({np_:.1f}%)</text>
      <text x="{80+np_/100*bar_w+6:.1f}" y="78" font-size="13" fill="#b2182b" font-weight="700">1 = High severity: {high} states ({hp_:.1f}%)</text>
      <text x="80" y="148" font-size="12" fill="#5d6b79">Threshold: 3.8355 fatalities per 1,000 victims &nbsp;|&nbsp; Validation: leave-one-out cross-validation</text>
    </svg>"""


def build_followup_svg() -> str:
    W, H, L, T, row_h = 1120, 360, 260, 48, 24
    max_f = max(i["flags"] for i in FOLLOW_UP_SUMMARY)
    rows = []
    for i, row in enumerate(FOLLOW_UP_SUMMARY):
        y = T + i * row_h
        wb = row["flags"] / max_f * 720
        rows.append(f'<text x="24" y="{y+14}" font-size="12" fill="#12212f" font-weight="600">{row["state"]}</text>')
        rows.append(f'<rect x="{L}" y="{y}" width="720" height="16" rx="8" fill="#e9eff6"/>')
        rows.append(f'<rect x="{L}" y="{y}" width="{wb:.1f}" height="16" rx="8" fill="#ef8a62"/>')
        rows.append(f'<text x="{L+740}" y="{y+12}" font-size="12" fill="#5d6b79">{row["flags"]} flags</text>')
    return f"""<svg viewBox="0 0 {W} {H}" width="100%" height="{H}">
      <rect x="16" y="12" width="{W-32}" height="{H-24}" rx="14" fill="#f8fbfe" stroke="#dbe4ee"/>
      <text x="40" y="36" font-size="14" font-weight="700" fill="#12212f">State Follow-Up Flag Summary (top 12 states)</text>
      {''.join(rows)}
    </svg>"""


def build_quality_svg() -> str:
    W, H, L, T = 1120, 220, 44, 60
    seg_w = 1020 / len(QUALITY_STAGES)
    blocks = []
    for i, item in enumerate(QUALITY_STAGES):
        x = L + i * seg_w
        blocks.append(f'<rect x="{x:.1f}" y="{T}" width="{seg_w-8:.1f}" height="34" rx="8" fill="#2a9d8f"/>')
        blocks.append(f'<text x="{x+seg_w/2:.1f}" y="{T+22}" text-anchor="middle" font-size="13" font-weight="700" fill="#fff">{item["label"]}</text>')
        blocks.append(f'<text x="{x+seg_w/2:.1f}" y="128" text-anchor="middle" font-size="11" fill="#5d6b79">{item["detail"]}</text>')
    return f"""<svg viewBox="0 0 {W} {H}" width="100%" height="{H}">
      <rect x="16" y="12" width="{W-32}" height="{H-24}" rx="14" fill="#f8fbfe" stroke="#dbe4ee"/>
      <text x="40" y="36" font-size="14" font-weight="700" fill="#12212f">Data Quality Pipeline Status</text>
      {''.join(blocks)}
    </svg>"""


def build_roadmap_svg() -> str:
    total_span = sum(i["span"] for i in ROADMAP_SEGMENTS)
    W, L, T, PW, H = 1120, 40, 60, 1040, 155
    unit = PW / total_span
    x = L
    segs, marks = [], []
    for item in ROADMAP_SEGMENTS:
        sw = item["span"] * unit
        segs.append(f'<rect x="{x:.1f}" y="{T}" width="{sw-6:.1f}" height="34" rx="8" fill="{item["color"]}"/>')
        segs.append(f'<text x="{x+sw/2:.1f}" y="{T+22}" text-anchor="middle" font-size="13" font-weight="700" fill="#fff">{item["label"]}</text>')
        x += sw
    labels = [("Wk 1-2","Scope"),("Wk 3","Desc."),("Wk 4","Preproc."),("Wk 5","Features"),("Wk 6-7","Models"),("Wk 8-9","Dashboard"),("Wk 10-11","Ethics"),("Wk 12","Closeout")]
    tx = L
    for lbl, sub in labels:
        marks.append(f'<text x="{tx:.1f}" y="130" font-size="10" fill="#5d6b79">{lbl}</text>')
        marks.append(f'<text x="{tx:.1f}" y="145" font-size="10" fill="#12212f" font-weight="600">{sub}</text>')
        tx += 130
    return f"""<svg viewBox="0 0 {W} {H}" width="100%" height="{H}">
      <rect x="16" y="24" width="{W-32}" height="{H-32}" rx="14" fill="#f8fbfe" stroke="#dbe4ee"/>
      <text x="40" y="42" font-size="13" font-weight="700" fill="#12212f">12-Week Project Roadmap</text>
      {''.join(segs)}{''.join(marks)}
    </svg>"""


# ─────────────────────────────────────────────────────────────────────────────
# Page builder
# ─────────────────────────────────────────────────────────────────────────────

def build_page() -> str:
    rec = SPONSOR_RECOMMENDATIONS
    imm_items = "".join(f"<li>{i}</li>" for i in rec["immediate"])
    st_items  = "".join(f"<li>{i}</li>" for i in rec["short_term"])
    lt_items  = "".join(f"<li>{i}</li>" for i in rec["long_term"])

    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8"/>
  <meta name="viewport" content="width=device-width,initial-scale=1"/>
  <title>Week 12 XN Presentation Dashboard</title>
  <style>
    :root{{--bg:#f4f7fb;--panel:#ffffff;--border:#dbe4ee;--ink:#12212f;--muted:#5d6b79;--accent:#1f4e79;}}
    *{{box-sizing:border-box;}}
    body{{margin:0;background:var(--bg);color:var(--ink);font-family:Segoe UI,Arial,sans-serif;}}
    .wrap{{max-width:1440px;margin:0 auto;padding:24px;}}
    .hero{{background:linear-gradient(135deg,#1f4e79,#244d5f);color:#fff;padding:22px 24px;border-radius:14px;margin-bottom:18px;}}
    .hero h1{{margin:0 0 6px;font-size:30px;}}
    .hero p{{margin:0;color:rgba(255,255,255,.88);}}
    .section{{background:var(--panel);border:1px solid var(--border);border-radius:14px;padding:18px;margin-top:16px;box-shadow:0 1px 2px rgba(0,0,0,.04);}}
    .tabs{{display:flex;gap:8px;flex-wrap:wrap;border-bottom:1px solid var(--border);padding-bottom:10px;margin-bottom:14px;}}
    .tab-btn{{appearance:none;border:1px solid var(--border);background:#f8fbfe;color:var(--ink);border-radius:999px;padding:9px 14px;font-size:13px;font-weight:700;cursor:pointer;}}
    .tab-btn.active{{background:var(--accent);color:#fff;border-color:var(--accent);}}
    .tab-panel{{display:none;}}.tab-panel.active{{display:block;}}
    .kpi-grid{{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:12px;}}
    .kpi-card{{border:1px solid var(--border);border-radius:12px;padding:16px;background:linear-gradient(180deg,#fff,#f8fbfe);min-height:108px;}}
    .kpi-label{{color:var(--muted);font-size:12px;text-transform:uppercase;letter-spacing:.04em;margin-bottom:8px;}}
    .kpi-value{{font-size:32px;font-weight:800;line-height:1.05;}}
    .kpi-sub{{color:var(--muted);font-size:12px;margin-top:4px;}}
    .grid-2{{display:grid;grid-template-columns:1.25fr .75fr;gap:12px;}}
    .grid-3{{display:grid;grid-template-columns:1fr 1fr 1fr;gap:12px;}}
    .panel-title{{margin:0 0 12px;font-size:17px;}}
    .bar-row{{display:grid;grid-template-columns:190px 1fr 80px;align-items:center;gap:10px;margin-bottom:9px;}}
    .bar-label,.bar-value{{font-size:13px;}}
    .bar-label{{color:var(--ink);font-weight:600;}}
    .bar-value{{text-align:right;color:var(--muted);font-variant-numeric:tabular-nums;}}
    .bar-track,.tier-track{{width:100%;height:14px;background:#e9eff6;border-radius:999px;overflow:hidden;}}
    .bar-fill{{height:100%;background:linear-gradient(90deg,#2a6f97,#1f4e79);border-radius:999px;}}
    .tier-row{{margin-bottom:12px;}}
    .tier-meta{{display:flex;justify-content:space-between;margin-bottom:5px;}}
    .tier-name{{font-weight:700;font-size:13px;}}
    .tier-count{{color:var(--muted);font-size:13px;}}
    .tier-fill{{height:100%;border-radius:999px;}}
    .note{{color:var(--muted);font-size:13px;line-height:1.55;}}
    table{{width:100%;border-collapse:collapse;font-size:13px;}}
    th,td{{border-bottom:1px solid #e6edf3;padding:9px 8px;text-align:left;white-space:nowrap;}}
    th{{position:sticky;top:0;background:#f8fbfe;z-index:1;font-size:12px;}}
    .table-wrap{{overflow:auto;max-height:540px;}}
    .two-note,.four-note{{display:grid;gap:12px;}}
    .two-note{{grid-template-columns:1fr 1fr;}}
    .four-note{{grid-template-columns:1fr 1fr;}}
    .small-card{{border:1px solid var(--border);border-radius:12px;padding:14px;background:#fbfdff;}}
    .small-title{{font-weight:700;margin-bottom:8px;font-size:14px;}}
    .small-big{{font-size:32px;font-weight:800;color:var(--accent);}}
    .timeline{{display:grid;grid-template-columns:1fr;gap:12px;}}
    .timeline-item{{display:grid;grid-template-columns:100px 1fr;gap:12px;align-items:start;}}
    .timeline-week{{font-weight:800;color:var(--accent);padding-top:12px;font-size:13px;}}
    .timeline-card{{border:1px solid var(--border);border-radius:12px;padding:14px;background:#fbfdff;}}
    .timeline-title{{font-weight:700;margin-bottom:6px;}}
    .chart-card{{border:1px solid var(--border);border-radius:12px;background:#fbfdff;padding:12px;margin-top:12px;}}
    .chart-title{{font-weight:700;margin-bottom:3px;font-size:15px;}}
    .chart-sub{{color:var(--muted);font-size:12px;margin-bottom:8px;}}
    .model-table{{width:100%;border-collapse:collapse;}}
    .model-table th,.model-table td{{border-bottom:1px solid #e6edf3;padding:9px 8px;text-align:left;font-size:13px;}}
    ul.rec-list{{margin:8px 0 0;padding-left:18px;}}
    ul.rec-list li{{margin-bottom:6px;font-size:13px;color:var(--muted);line-height:1.5;}}
    @media(max-width:1100px){{.kpi-grid,.grid-2,.grid-3,.two-note,.four-note{{grid-template-columns:1fr 1fr;}}}}
    @media(max-width:720px){{.kpi-grid,.grid-2,.grid-3,.two-note,.four-note{{grid-template-columns:1fr;}}
      .bar-row{{grid-template-columns:110px 1fr 62px;}}
      .timeline-item{{grid-template-columns:1fr;}}
      .hero h1{{font-size:22px;}}}}
  </style>
</head>
<body>
<div class="wrap">
  <div class="hero">
    <h1>Week 12 Presentation Dashboard</h1>
    <p>All 12 weeks of the XN project — data story, modeling, audit, sponsor recommendations, and ethics in one place.</p>
  </div>

  <div class="section">
    <div class="tabs">
      <button class="tab-btn active" data-tab="overview">Overview</button>
      <button class="tab-btn" data-tab="data-story">Data Story</button>
      <button class="tab-btn" data-tab="modeling">Modeling</button>
      <button class="tab-btn" data-tab="audit">Prediction Audit</button>
      <button class="tab-btn" data-tab="target">Target Construction</button>
      <button class="tab-btn" data-tab="recommendations">Recommendations</button>
      <button class="tab-btn" data-tab="ethics">Ethics &amp; Limitations</button>
      <button class="tab-btn" data-tab="timeline">Timeline</button>
      <button class="tab-btn" data-tab="takeaways">Key Takeaways</button>
      <button class="tab-btn" data-tab="quality">Data Quality</button>
      <button class="tab-btn" data-tab="details">Details</button>
    </div>

    <!-- ── OVERVIEW ── -->
    <div class="tab-panel active" id="tab-overview">
      <div class="kpi-grid">
        <div class="kpi-card">
          <div class="kpi-label">States Analyzed</div>
          <div class="kpi-value">{KPI['states_covered']}</div>
          <div class="kpi-sub">51-state analytic file (NCANDS 2017)</div>
        </div>
        <div class="kpi-card">
          <div class="kpi-label">Immediate Review States</div>
          <div class="kpi-value" style="color:#b2182b;">{KPI['immediate_review_states']}</div>
          <div class="kpi-sub">Predicted probability &gt; 0.75</div>
        </div>
        <div class="kpi-card">
          <div class="kpi-label">Highest-Risk State</div>
          <div class="kpi-value" style="font-size:24px;">{KPI['top_state']}</div>
          <div class="kpi-sub">Predicted probability {KPI['top_state_prob']:.3f}</div>
        </div>
        <div class="kpi-card">
          <div class="kpi-label">Best Model</div>
          <div class="kpi-value" style="font-size:22px;">{KPI['best_model']}</div>
          <div class="kpi-sub">F1 {KPI['best_model_f1']:.3f} · Accuracy {KPI['best_model_accuracy']:.3f}</div>
        </div>
      </div>
      <div class="chart-card">
        <div class="chart-title">12-Week Project Roadmap</div>
        {build_roadmap_svg()}
      </div>
      <div class="two-note" style="margin-top:12px;">
        <div class="small-card">
          <div class="small-title">Project Summary</div>
          <div class="note">From raw NCANDS tables → preprocessing → feature engineering → model comparison → prediction audit → sponsor dashboard. 51 states, 9 variables, 2 classifiers, 4 recommendation tiers.</div>
        </div>
        <div class="small-card">
          <div class="small-title">What the audience should remember</div>
          <div class="note">The strongest model signal is <strong>follow_up_flag_count</strong>. The four Immediate Review states (Pennsylvania, Washington, Tennessee, Idaho) each carry the maximum flag count of 3 and represent the clearest cases for KARA's attention.</div>
        </div>
      </div>
    </div>

    <!-- ── DATA STORY ── -->
    <div class="tab-panel" id="tab-data-story">
      <div class="chart-card">
        <div class="chart-title">Figure 1. National Child Fatality Trend (2013–2017)</div>
        <div class="chart-sub">Child fatalities rose 9% from 1,548 to 1,688 — faster than the 2.7% rise in total victims, indicating increasing case severity.</div>
        {build_fatality_trend_svg()}
      </div>
      <div class="chart-card">
        <div class="chart-title">Figure 2. Top 10 States by Absolute Fatalities (2017)</div>
        <div class="chart-sub">Large states lead in absolute counts. Note: these figures reflect population size, not risk level — see rate-adjusted table below.</div>
        {build_absolute_bars()}
      </div>
      <div class="chart-card">
        <div class="chart-title">Table 1. Top 10 States by Fatality Rate per 100,000 Children (2017)</div>
        <div class="chart-sub">Rate-adjusted comparison reveals Mississippi, Arkansas, and Indiana as highest-burden states — very different from absolute counts.</div>
        {build_rate_table()}
        {build_rate_rows()}
      </div>
      <div class="chart-card">
        <div class="chart-title">Figure 3. National Unique Child Victims Trend (2013–2017)</div>
        <div class="chart-sub">Victim counts are relatively stable (+2.7%), but fatalities rose faster — signaling worsening severity, not just more cases.</div>
        {build_victim_trend_svg()}
      </div>
      <div class="chart-card">
        <div class="chart-title">Figure 4. Maltreatment Type Distribution (2017)</div>
        <div class="chart-sub">Neglect is the dominant category (64.1%), reinforcing the importance of family support and prevention programs.</div>
        {build_maltreatment_pie_svg()}
        {build_maltreatment_table()}
      </div>
      <div class="chart-card">
        <div class="chart-title">Figure 5. Perpetrators by Relationship to Victim (2017)</div>
        <div class="chart-sub">~77% of perpetrators are parents or primary caregivers — maltreatment is primarily a within-household issue.</div>
        {build_perpetrator_svg()}
      </div>
      <div class="chart-card">
        <div class="chart-title">Figure 6. Referral Screening Outcomes (2017)</div>
        <div class="chart-sub">62.4% of referrals are screened in for investigation; 37.6% are screened out.</div>
        {build_screening_svg()}
      </div>
      <div class="chart-card">
        <div class="chart-title">Figure 7. Victims by Age Group (2017)</div>
        <div class="chart-sub">Children under age 5 account for 72% of national victims — the most vulnerable group requiring early intervention.</div>
        {build_age_group_svg()}
      </div>
    </div>

    <!-- ── MODELING ── -->
    <div class="tab-panel" id="tab-modeling">
      <div class="chart-card">
        <div class="chart-title">Model Performance Comparison</div>
        <div class="chart-sub">Logistic Regression outperforms KNN on all four metrics (leave-one-out CV, 51 states).</div>
        {build_model_svg()}
        <table class="model-table" style="margin-top:12px;">
          <thead><tr><th>Model</th><th>Accuracy</th><th>Precision</th><th>Recall</th><th>F1</th></tr></thead>
          <tbody>{build_model_rows()}</tbody>
        </table>
        <div class="note" style="margin-top:10px;">Logistic Regression recall (0.846 vs 0.769) matters most here — missing a genuinely high-severity state (false negative) is the most costly error in a child welfare context.</div>
      </div>
      <div class="chart-card">
        <div class="chart-title">Feature Correlations with Target</div>
        <div class="chart-sub">Pearson r between each feature and high_fatality_severity_flag. follow_up_flag_count is the dominant signal.</div>
        {build_corr_rows()}
      </div>
      <div class="chart-card">
        <div class="chart-title">Logistic Regression Coefficients (fit on full 51-state dataset)</div>
        <div class="chart-sub">Purple = raises predicted probability · Red = lowers predicted probability. Coefficients are directional, not causal.</div>
        {build_coef_rows()}
      </div>
      <div class="two-note" style="margin-top:12px;">
        <div class="small-card">
          <div class="small-title">Confusion matrix (LOO-CV)</div>
          <div class="note">TP: 11 &nbsp;·&nbsp; TN: 34 &nbsp;·&nbsp; FP: 4 &nbsp;·&nbsp; FN: 2<br/>45 of 51 states correctly classified (88.2%)</div>
        </div>
        <div class="small-card">
          <div class="small-title">Why follow_up_flag_count dominates</div>
          <div class="note">Coefficient +3.1373 — more than 4× any other feature. States with 3 flags have predicted probabilities above 0.94 in every case.</div>
        </div>
      </div>
    </div>

    <!-- ── PREDICTION AUDIT ── -->
    <div class="tab-panel" id="tab-audit">
      <div class="small-card" style="margin-bottom:12px;">
        <div class="small-title">Audit Summary</div>
        <div class="note">Full prediction audit comparing leave-one-out predictions against actual labels for all 51 states. 45 correct (88.2%), 6 misclassified (4 false positives, 2 false negatives).</div>
      </div>
      <div class="table-wrap">
        <table>
          <thead><tr><th>State</th><th>Classification</th><th>Actual Label</th><th>Predicted Label</th><th>Pred. Probability</th><th>Fatalities/1k</th><th>Follow-Up Flags</th></tr></thead>
          <tbody>{build_misclassified_rows()}</tbody>
        </table>
      </div>
      <div class="two-note" style="margin-top:12px;">
        <div class="small-card">
          <div class="small-title">🔴 False Negatives (missed high-severity states)</div>
          <div class="note"><strong>Arkansas</strong> and <strong>Mississippi</strong> are genuinely high-severity states the model failed to flag. Mississippi's probability of only 0.012 despite a fatality rate of 3.84 reflects its 0 follow-up flags — showing a state can have high severity without triggering the composite flags. This is the most critical error type in child welfare.</div>
        </div>
        <div class="small-card">
          <div class="small-title">🔵 False Positives (low-severity states incorrectly flagged)</div>
          <div class="note"><strong>Delaware, Nebraska, Hawaii, New Hampshire</strong> all carry 2 follow-up flags, which drove high predicted probabilities despite actual low-severity classification. These four states warrant manual review before escalation — their flag profiles may reflect data artifacts rather than genuine risk.</div>
        </div>
      </div>
    </div>

    <!-- ── TARGET CONSTRUCTION ── -->
    <div class="tab-panel" id="tab-target">
      <div class="two-note">
        <div class="small-card">
          <div class="small-title">Modeling-ready state table</div>
          <div class="note">51 states × 9 variables. Six features: screened_in_share, under5_victim_share, investigation_to_victim_ratio, follow_up_flag_count, Victims_2017, Investigated_2017.</div>
        </div>
        <div class="small-card">
          <div class="small-title">High-severity threshold</div>
          <div class="note">3.8355 fatalities per 1,000 victims. 13 states = high severity (25.5%), 38 states = not high (74.5%).</div>
        </div>
      </div>
      <div class="chart-card">
        <div class="chart-title">Target Variable Balance</div>
        {build_target_balance_svg()}
      </div>
      <div class="chart-card">
        <div class="chart-title">State Follow-Up Flag Summary</div>
        <div class="chart-sub">States with 3 flags fall into Immediate Review; states with 2 flags are Priority Review candidates.</div>
        {build_followup_svg()}
      </div>
      <div class="chart-card" style="margin-top:12px;">
        <div class="chart-title">Modeling-Ready State Table (first 10 rows)</div>
        {build_model_ready_table()}
      </div>
    </div>

    <!-- ── RECOMMENDATIONS ── -->
    <div class="tab-panel" id="tab-recommendations">
      <div class="four-note">
        <div class="small-card">
          <div class="small-title">🚨 Immediate Actions</div>
          <ul class="rec-list">{imm_items}</ul>
        </div>
        <div class="small-card">
          <div class="small-title">📅 Short-Term Actions</div>
          <ul class="rec-list">{st_items}</ul>
        </div>
      </div>
      <div class="small-card" style="margin-top:12px;">
        <div class="small-title">🔭 Long-Term Actions</div>
        <ul class="rec-list">{lt_items}</ul>
      </div>
      <div class="chart-card">
        <div class="chart-title">Recommendation Tier Mix</div>
        <div class="chart-sub">51 states assigned to 4 tiers based on Logistic Regression predicted probability.</div>
        {build_tier_rows()}
        <div class="two-note" style="margin-top:12px;">
          <div class="small-card">
            <div class="small-title">Tier definitions</div>
            <div class="note">Immediate Review: prob &gt; 0.75 &nbsp;·&nbsp; Priority Review: 0.50–0.75 &nbsp;·&nbsp; Review: 0.25–0.50 &nbsp;·&nbsp; Monitor: &lt; 0.25</div>
          </div>
          <div class="small-card">
            <div class="small-title">Tier calibration</div>
            <div class="note">Average probability increases monotonically from Monitor (0.045) → Immediate Review (0.965). Average fatality rate follows the same pattern.</div>
          </div>
        </div>
      </div>
      <div class="chart-card">
        <div class="chart-title">Top 15 Priority States by Predicted Probability</div>
        {build_state_bars()}
      </div>
    </div>

    <!-- ── ETHICS & LIMITATIONS ── -->
    <div class="tab-panel" id="tab-ethics">
      <div class="four-note">
        {build_ethics_cards()}
      </div>
      <div class="small-card" style="margin-top:12px;">
        <div class="small-title">Responsible Use Statement</div>
        <div class="note">This project is built for prioritization, discussion, and advocacy — not for replacing child welfare professionals or making automated decisions. All outputs represent decision support and should be reviewed by qualified practitioners before any action is taken. The model is an exploratory proof-of-concept on a 51-observation dataset and does not constitute a validated risk assessment instrument.</div>
      </div>
      <div class="small-card" style="margin-top:12px;">
        <div class="small-title">Future Improvements to Address Limitations</div>
        <div class="note">
          • Incorporate socioeconomic and demographic covariates to reduce omitted variable bias.<br/>
          • Move from state-level to individual-level NCANDS Child File data.<br/>
          • Extend to longitudinal multi-year cohort analysis (2018–2022).<br/>
          • Test fairness metrics across racial and economic demographic subgroups.
        </div>
      </div>
    </div>

    <!-- ── TIMELINE ── -->
    <div class="tab-panel" id="tab-timeline">
      <div class="timeline">{build_timeline_rows()}</div>
    </div>

    <!-- ── KEY TAKEAWAYS ── -->
    <div class="tab-panel" id="tab-takeaways">
      <div class="four-note">{build_takeaway_cards()}</div>
    </div>

    <!-- ── DATA QUALITY ── -->
    <div class="tab-panel" id="tab-quality">
      <div class="chart-card">
        <div class="chart-title">Data Quality Pipeline</div>
        {build_quality_svg()}
      </div>
      <div class="chart-card">
        <div class="chart-title">Preprocessing Validation Summary (per dataset)</div>
        <div class="chart-sub">All 7 datasets inspected for row/column integrity and missing values before integration.</div>
        <table class="model-table" style="margin-top:8px;">
          <thead><tr><th>Dataset</th><th>Rows</th><th>Columns</th><th>Missing Values</th></tr></thead>
          <tbody>{build_quality_table_rows()}</tbody>
        </table>
      </div>
      <div class="note" style="margin-top:12px;">
        The final analytic file was created after cleaning workbook values, standardizing numeric columns, and checking the final 51-state summary used in the dashboard. Maltreatment (94 missing) and Perpetrators (111 missing) datasets contain partial state-level data — both were handled during preprocessing and the analytic file uses imputed or excluded values where appropriate.
      </div>
    </div>

    <!-- ── DETAILS ── -->
    <div class="tab-panel" id="tab-details">
      <div class="table-wrap">
        <table>
          <thead><tr>
            <th>State</th><th>Tier</th><th>Pred. Probability</th>
            <th>Fatalities/1k Victims</th><th>Follow-Up Flags</th>
            <th>Victims 2017</th><th>Investigated 2017</th>
            <th>Screened-In</th><th>Under-5 Share</th>
          </tr></thead>
          <tbody>{build_details_rows()}</tbody>
        </table>
      </div>
      <div class="note" style="margin-top:12px;">
        Top 15 states from the dashboard-ready summary table. Tiers based on Logistic Regression predicted probability from leave-one-out cross-validation on 51-state NCANDS 2017 data. For presentation and discussion only — not for individual-level decisions.
      </div>
    </div>

  </div><!-- /section -->

  <div class="section">
    <div class="note">
      Dashboard note: recommendation tiers are based on Logistic Regression predicted probabilities from leave-one-out CV on 51 state-level observations (NCANDS 2017). This page is for presentation and discussion only, not for individual-level decisions.
    </div>
  </div>
</div>

<script>
  const btns = document.querySelectorAll('.tab-btn');
  const tabMap = {{}};
  document.querySelectorAll('.tab-panel').forEach(p => tabMap[p.id.replace('tab-','')] = p);
  btns.forEach(btn => btn.addEventListener('click', () => {{
    btns.forEach(b => b.classList.remove('active'));
    Object.values(tabMap).forEach(p => p.classList.remove('active'));
    btn.classList.add('active');
    tabMap[btn.dataset.tab].classList.add('active');
  }}));
</script>
</body>
</html>"""


@app.get("/", response_class=HTMLResponse)
def home() -> str:
    return build_page()


@app.get("/api/summary")
def api_summary():
    return JSONResponse({
        "kpi": KPI,
        "tier_counts": [{"tier": t, "count": c} for t, c, _ in TIER_COUNTS],
        "top_states": TOP_STATES,
        "model_results": MODEL_RESULTS,
        "coefficients": COEFFICIENTS,
        "misclassified": MISCLASSIFIED,
        "sponsor_recommendations": SPONSOR_RECOMMENDATIONS,
        "timeline": TIMELINE,
    })


@app.get("/health")
def health():
    return {"status": "ok"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("week12_fastapi_presentation_dashboard:app",
                host="127.0.0.1", port=8001, reload=False)