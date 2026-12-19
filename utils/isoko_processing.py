"""Isoko customer segmentation preprocessing, matching Question 1."""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd
from sklearn.preprocessing import StandardScaler

from utils.constants import ISOKO_FEATURES

ISOKO_RANGE_CHECKS = {
    "Age": (1, 120),
    "MonthlyIncome_RWF": (0, None),
    "VisitsPerMonth": (0, None),
    "AvgBasket_RWF": (0, None),
    "MoMoPayment_Percent": (0, 100),
    "Distance_km": (0, None),
    "Membership_Months": (0, None),
}


def coerce_isoko_numeric(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    for col in ISOKO_FEATURES:
        if col in out.columns:
            out[col] = pd.to_numeric(out[col], errors="coerce")
    return out


def clean_isoko_training(raw: pd.DataFrame) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Reproduce Question 1 cleaning: drop duplicate IDs, fix impossible values, impute."""
    notes: dict[str, Any] = {
        "original_rows": int(len(raw)),
        "original_columns": int(raw.shape[1]),
        "missing_before": raw.isna().sum().to_dict(),
        "duplicate_customer_ids": int(raw["CustomerID"].duplicated().sum()) if "CustomerID" in raw.columns else 0,
    }
    df = raw.copy()
    if "CustomerID" in df.columns:
        df = df.drop_duplicates(subset=["CustomerID"], keep="first")
    if "Gender" in df.columns:
        df["Gender"] = df["Gender"].astype(str).str.strip().str.title()
    if "District" in df.columns:
        df["District"] = df["District"].astype(str).str.strip().str.title()

    df = coerce_isoko_numeric(df)
    df.loc[df["Age"] <= 0, "Age"] = np.nan
    df.loc[df["Distance_km"] < 0, "Distance_km"] = np.nan
    df.loc[df["MoMoPayment_Percent"] > 100, "MoMoPayment_Percent"] = 100

    medians = {col: float(df[col].median()) for col in ISOKO_FEATURES}
    for col in ISOKO_FEATURES:
        df[col] = df[col].fillna(medians[col])

    gender_mode = None
    district_mode = None
    if "Gender" in df.columns:
        gender_mode = str(df["Gender"].mode().iloc[0])
        df["Gender"] = df["Gender"].replace({"Nan": np.nan, "None": np.nan}).fillna(gender_mode)
    if "District" in df.columns:
        district_mode = str(df["District"].mode().iloc[0])
        df["District"] = df["District"].replace({"Nan": np.nan, "None": np.nan}).fillna(district_mode)

    notes["rows_after_cleaning"] = int(len(df))
    notes["medians"] = medians
    notes["gender_mode"] = gender_mode
    notes["district_mode"] = district_mode
    return df.reset_index(drop=True), notes


def apply_isoko_training_rules(df: pd.DataFrame, artefacts: dict[str, Any]) -> pd.DataFrame:
    """Apply saved cleaning rules to new records."""
    out = df.copy()
    if "Gender" in out.columns:
        out["Gender"] = out["Gender"].astype(str).str.strip().str.title()
        out["Gender"] = out["Gender"].replace({"Nan": np.nan, "None": np.nan, "": np.nan})
        out["Gender"] = out["Gender"].fillna(artefacts.get("gender_mode", "Female"))
    if "District" in out.columns:
        out["District"] = out["District"].astype(str).str.strip().str.title()
        out["District"] = out["District"].replace({"Nan": np.nan, "None": np.nan, "": np.nan})
        out["District"] = out["District"].fillna(artefacts.get("district_mode", "Gasabo"))

    out = coerce_isoko_numeric(out)
    out.loc[out["Age"] <= 0, "Age"] = np.nan
    out.loc[out["Distance_km"] < 0, "Distance_km"] = np.nan
    out.loc[out["MoMoPayment_Percent"] > 100, "MoMoPayment_Percent"] = 100
    medians = artefacts["medians"]
    for col in ISOKO_FEATURES:
        out[col] = out[col].fillna(medians[col])
    return out


def validate_isoko_ranges(df: pd.DataFrame) -> dict[str, int]:
    invalid_counts: dict[str, int] = {}
    for col, (lower, upper) in ISOKO_RANGE_CHECKS.items():
        if col not in df.columns:
            continue
        series = pd.to_numeric(df[col], errors="coerce")
        invalid = series < lower
        if upper is not None:
            invalid = invalid | (series > upper)
        invalid_counts[col] = int(invalid.fillna(False).sum())
    return invalid_counts


def validate_new_isoko_records(
    df: pd.DataFrame,
    *,
    allow_imputation: bool,
) -> tuple[pd.DataFrame, list[str]]:
    errors: list[str] = []
    missing_cols = [c for c in ISOKO_FEATURES if c not in df.columns]
    if missing_cols:
        errors.append("Missing required columns: " + ", ".join(missing_cols))
        return df, errors

    work = coerce_isoko_numeric(df)
    if work.empty:
        errors.append("The uploaded file contains no rows.")
        return work, errors

    if not allow_imputation:
        range_issues = validate_isoko_ranges(work)
        bad_range_cols = [c for c, n in range_issues.items() if n]
        if bad_range_cols:
            details = ", ".join(f"{c} ({range_issues[c]} invalid)" for c in bad_range_cols)
            errors.append("Out-of-range values found: " + details)
        missing_mask = work[ISOKO_FEATURES].isna().any(axis=1)
        if missing_mask.any():
            errors.append(
                f"{int(missing_mask.sum())} record(s) have missing clustering features. "
                "Complete every required field before testing the record."
            )
    else:
        all_missing = work[ISOKO_FEATURES].isna().all(axis=1)
        if all_missing.any():
            errors.append(
                f"{int(all_missing.sum())} record(s) have no clustering features and cannot be scored."
            )
    return work, errors


def fit_isoko_scaler(df: pd.DataFrame) -> StandardScaler:
    scaler = StandardScaler()
    scaler.fit(df[ISOKO_FEATURES])
    return scaler


def scale_isoko_features(df: pd.DataFrame, scaler: StandardScaler) -> np.ndarray:
    return scaler.transform(df[ISOKO_FEATURES])
