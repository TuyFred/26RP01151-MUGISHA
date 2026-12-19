"""Healthcare facility-month preprocessing, matching Question 2."""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd
from sklearn.preprocessing import StandardScaler

from utils.constants import HEALTH_FEATURES

HEALTH_RANGE_CHECKS = {
    "Outpatient_Visits": (0, None),
    "Maternal_Visits": (0, None),
    "Immunization_Visits": (0, None),
    "Malaria_Cases": (0, None),
    "Respiratory_Cases": (0, None),
    "Medicine_Stockout_Days": (0, 31),
}


def coerce_health_numeric(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    for col in HEALTH_FEATURES:
        if col in out.columns:
            out[col] = pd.to_numeric(out[col], errors="coerce")
    if "Month" in out.columns:
        out["Month"] = pd.to_numeric(out["Month"], errors="coerce")
    return out


def clean_health_training(raw: pd.DataFrame) -> tuple[pd.DataFrame, dict[str, Any]]:
    notes: dict[str, Any] = {
        "original_rows": int(len(raw)),
        "original_columns": int(raw.shape[1]),
        "missing_before": raw[HEALTH_FEATURES].isna().sum().to_dict() if set(HEALTH_FEATURES).issubset(raw.columns) else {},
        "duplicate_rows": int(raw.duplicated().sum()),
    }
    df = coerce_health_numeric(raw)
    medians = {col: float(df[col].median()) for col in HEALTH_FEATURES}
    for col in HEALTH_FEATURES:
        df[col] = df[col].fillna(medians[col])
    notes["medians"] = medians
    notes["rows_after_cleaning"] = int(len(df))
    return df.reset_index(drop=True), notes


def apply_health_training_rules(df: pd.DataFrame, artefacts: dict[str, Any]) -> pd.DataFrame:
    out = coerce_health_numeric(df)
    medians = artefacts["medians"]
    for col in HEALTH_FEATURES:
        out[col] = out[col].fillna(medians[col])
    return out


def validate_health_ranges(df: pd.DataFrame) -> dict[str, int]:
    invalid_counts: dict[str, int] = {}
    for col, (lower, upper) in HEALTH_RANGE_CHECKS.items():
        if col not in df.columns:
            continue
        series = pd.to_numeric(df[col], errors="coerce")
        invalid = series < lower
        if upper is not None:
            invalid = invalid | (series > upper)
        invalid_counts[col] = int(invalid.fillna(False).sum())
    return invalid_counts


def validate_new_health_records(
    df: pd.DataFrame,
    *,
    allow_imputation: bool,
) -> tuple[pd.DataFrame, list[str]]:
    errors: list[str] = []
    missing_cols = [c for c in HEALTH_FEATURES if c not in df.columns]
    if missing_cols:
        errors.append("Missing required columns: " + ", ".join(missing_cols))
        return df, errors

    work = coerce_health_numeric(df)
    if work.empty:
        errors.append("The uploaded file contains no rows.")
        return work, errors

    if not allow_imputation:
        range_issues = validate_health_ranges(work)
        bad_range_cols = [c for c, n in range_issues.items() if n]
        if bad_range_cols:
            details = ", ".join(f"{c} ({range_issues[c]} invalid)" for c in bad_range_cols)
            errors.append("Out-of-range values found: " + details)
        missing_mask = work[HEALTH_FEATURES].isna().any(axis=1)
        if missing_mask.any():
            errors.append(
                f"{int(missing_mask.sum())} record(s) have missing clustering features. "
                "Complete every required field before testing the record."
            )
    else:
        all_missing = work[HEALTH_FEATURES].isna().all(axis=1)
        if all_missing.any():
            errors.append(
                f"{int(all_missing.sum())} record(s) have no clustering features and cannot be scored."
            )
    return work, errors


def fit_health_scaler(df: pd.DataFrame) -> StandardScaler:
    scaler = StandardScaler()
    scaler.fit(df[HEALTH_FEATURES])
    return scaler


def scale_health_features(df: pd.DataFrame, scaler: StandardScaler) -> np.ndarray:
    return scaler.transform(df[HEALTH_FEATURES])
