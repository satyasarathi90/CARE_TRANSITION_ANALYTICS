from __future__ import annotations

# Column mapping for the dataset.
# Update these if your CSV uses different headers.

COLUMN_MAP = {
    "Date": "Date",
    "cbp_custody_in": "Children apprehended and placed in CBP custody", 
    "cbp_custody_active": "Children in CBP custody",
    "cbp_to_hhs": "Children transferred out of CBP custody",
    "hhs_care_active": "Children in HHS Care",
    "hhs_discharged": "Children discharged from HHS Care",
}

REQUIRED_COLUMNS = list(COLUMN_MAP.keys())

# Stage naming (for plots)
STAGES = {
    "cbp_custody_active": "CBP custody (active)",
    "hhs_care_active": "HHS care (active)",
    "hhs_discharged": "Sponsor placement / exits (discharged)",
}

# KPI defaults for alerts
ALERT_THRESHOLDS = {
    # Lower is worse; values are in ratio space.
    "transfer_efficiency_min": 0.60,
    "discharge_effectiveness_min": 0.60,

    # For backlog imbalance; higher indicates worse backlog severity.
    # See analytics/backlog.py for exact definition.
    "backlog_accumulation_max": 0.05,

    # Outcome stability: higher means more stable (lower variability)
    # Score implementation is normalized to [0, 1]
    "outcome_stability_min": 0.60,
}

