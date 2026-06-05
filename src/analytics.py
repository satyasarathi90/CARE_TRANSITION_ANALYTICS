from __future__ import annotations

import numpy as np
import pandas as pd

from .config import COLUMN_MAP


def _safe_ratio(n: pd.Series, d: pd.Series) -> pd.Series:
    n = pd.to_numeric(n, errors="coerce")
    d = pd.to_numeric(d, errors="coerce")
    out = n / d
    out = out.replace([np.inf, -np.inf], np.nan)
    return out


def compute_kpis(df: pd.DataFrame) -> pd.DataFrame:
    """Compute KPI time series for the care pipeline.

    Input df columns are expected to include:
      - Date
      - Children apprehended and placed in CBP custody
      - Children in CBP custody
      - Children transferred out of CBP custody
      - Children in HHS Care
      - Children discharged from HHS Care

    Returns a dataframe indexed by Date with additional KPI columns.
    """

    # Semantic labels as in COLUMN_MAP values.
    date_col = COLUMN_MAP["Date"]
    cbp_in = COLUMN_MAP["cbp_custody_in"]
    cbp_active = COLUMN_MAP["cbp_custody_active"]
    cbp_to_hhs = COLUMN_MAP["cbp_to_hhs"]
    hhs_active = COLUMN_MAP["hhs_care_active"]
    hhs_discharged = COLUMN_MAP["hhs_discharged"]

    # Defensive: map from expected labels to actual columns.
    # Our loader returns Date and mapped COLUMN_MAP values directly.
    # Ensure these exist.
    for c in [date_col, cbp_in, cbp_active, cbp_to_hhs, hhs_active, hhs_discharged]:
        if c not in df.columns:
            raise ValueError(f"Missing expected column '{c}'. Available: {list(df.columns)}")

    out = df.copy()
    out = out.sort_values(date_col)
    out = out.rename(columns={date_col: "Date"})

    # KPI definitions (ratio-based with NaN handling)
    out["transfer_efficiency_ratio"] = _safe_ratio(out[cbp_to_hhs], out[cbp_active])
    out["discharge_effectiveness_index"] = _safe_ratio(out[hhs_discharged], out[hhs_active])

    total_entries = out[cbp_in]
    total_exits = out[hhs_discharged]
    out["pipeline_throughput_rate"] = _safe_ratio(total_exits, total_entries)

    # Backlog / delay severity:
    # backlog_accumulation_rate compares daily inflow vs daily exits.
    # Using rolling imbalance per day; higher means growing backlog.
    out["daily_imbalance"] = total_entries - total_exits
    window = 14
    imbalance_smooth = out["daily_imbalance"].rolling(window, min_periods=max(3, window // 4)).mean()
    # Normalize by CBP active or total entries to keep it scale-ish.
    norm = out[cbp_active].replace(0, np.nan)
    out["backlog_accumulation_rate"] = _safe_ratio(imbalance_smooth.abs(), norm)

    # Outcome stability score:
    # 1 - coefficient of variation of discharge effectiveness over rolling window.
    eff = out["discharge_effectiveness_index"]
    rolling_mean = eff.rolling(window, min_periods=max(3, window // 4)).mean()
    rolling_std = eff.rolling(window, min_periods=max(3, window // 4)).std()
    cv = _safe_ratio(rolling_std, rolling_mean.replace(0, np.nan))
    out["outcome_stability_score"] = (1 - cv).clip(lower=0, upper=1)

    # Temporal features
    out["weekday"] = out["Date"].dt.day_name()
    out["is_weekend"] = out["Date"].dt.dayofweek >= 5

    return out

