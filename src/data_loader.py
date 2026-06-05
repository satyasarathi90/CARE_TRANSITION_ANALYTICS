from __future__ import annotations

import pandas as pd

from .config import COLUMN_MAP


def _clean_columns(columns: list[str]) -> dict[str, str]:
    """Map raw columns to normalized lookup keys."""
    cleaned = {}
    for c in columns:
        cleaned_key = str(c).strip().lower()
        cleaned[cleaned_key] = c
    return cleaned


def load_dataset(csv_path: str) -> pd.DataFrame:
    """Load the dataset and normalize required columns.

    Expected semantic columns are defined in src/config.py COLUMN_MAP.
    The CSV can contain exact original headers; if not, update COLUMN_MAP.
    """
    df = pd.read_csv(csv_path)

    # Basic validation / normalize column names.
    df.columns = [str(c).strip() for c in df.columns]
    lookup = _clean_columns(list(df.columns))

    normalized = {}
    for required_key, mapped_header in COLUMN_MAP.items():
        # mapped_header is the semantic header key to match in CSV by label.
        # We accept exact match or case/space-insensitive match.
        mapped_norm = str(mapped_header).strip().lower()
        if mapped_norm in lookup:
            normalized[required_key] = lookup[mapped_norm]
        else:
            # Also try matching semantic keys themselves (in case dataset uses them)
            required_norm = str(required_key).strip().lower()
            if required_norm in lookup:
                normalized[required_key] = lookup[required_norm]
            else:
                raise ValueError(
                    f"Missing column for '{required_key}'. Expected header like '{mapped_header}'. "
                    f"Available columns: {list(df.columns)}"
                )

    out = pd.DataFrame()
    # Robust date parsing (dataset dates look like: "December 21, 2025")
    out["Date"] = pd.to_datetime(df[normalized["Date"]].astype(str).str.strip(), errors="coerce")

    # Drop rows where Date is missing/unparseable.
    # This makes the dashboard resilient to partially-filled exports.
    out = out.loc[~out["Date"].isna()].copy()

    # Transfer numeric cols (align with filtered Date rows)

    for k in COLUMN_MAP:
        if k == "Date":
            continue
        col = normalized[k]
        out[COLUMN_MAP[k]] = pd.to_numeric(df[col], errors="coerce")

    # Ensure required semantic columns exist in output under mapped_header names.
    # COLUMN_MAP values are already the desired output column labels.
    # We keep COLUMN_MAP[k] labels so analytics code can reference by those labels.
    return out

