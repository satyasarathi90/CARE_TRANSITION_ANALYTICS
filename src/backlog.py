from __future__ import annotations

import numpy as np
import pandas as pd


def detect_backlog_periods(df: pd.DataFrame, imbalance_col: str = "daily_imbalance", smooth_col: str = "backlog_accumulation_rate"):
    """Detect sustained backlog accumulation periods.

    Heuristic:
    - backlog accumulation rate over a rolling window indicates rising imbalance.
    - A backlog period starts when backlog_accumulation_rate exceeds its median + IQR/2
      and persists for N days.
    """
    if imbalance_col not in df.columns or smooth_col not in df.columns:
        raise ValueError(f"Missing columns. Need '{imbalance_col}' and '{smooth_col}'.")

    series = df[smooth_col].astype(float)
    valid = series.dropna()
    if len(valid) < 5:
        return pd.DataFrame(columns=["start_date", "end_date", "max_backlog_severity"])

    q1 = float(valid.quantile(0.25))
    q3 = float(valid.quantile(0.75))
    threshold = valid.median() + (q3 - q1) / 2

    is_bad = series >= threshold

    # Persist for at least 5 consecutive days (configurable later)
    min_len = 5

    periods = []
    start = None
    for i, flag in enumerate(is_bad.values):
        if flag and start is None:
            start = i
        if (not flag or i == len(is_bad) - 1) and start is not None:
            end = i if not flag else i
            if end - start + 1 >= min_len:
                sub = df.iloc[start : end + 1]
                periods.append(
                    {
                        "start_date": sub["Date"].iloc[0],
                        "end_date": sub["Date"].iloc[-1],
                        "max_backlog_severity": float(sub[smooth_col].max()),
                    }
                )
            start = None

    return pd.DataFrame(periods)

