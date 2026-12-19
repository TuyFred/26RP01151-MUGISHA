"""Compare deployed predictions with the original notebook cluster labels."""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from utils.prediction import load_health_pipeline, load_isoko_pipeline, predict_health, predict_isoko


def test_isoko() -> None:
    pipeline = load_isoko_pipeline()
    raw = pd.read_csv(ROOT / "data" / "isoko_customers.csv")
    labeled = pd.read_csv(ROOT / "data" / "isoko_labeled.csv")
    result, errors = predict_isoko(raw, pipeline, allow_imputation=True)
    assert not errors, errors
    merged = result.merge(labeled[["CustomerID", "KMeans_Cluster"]], on="CustomerID", suffixes=("_pred", "_true"))
    match = (merged["KMeans_Cluster_pred"] == merged["KMeans_Cluster_true"]).mean()
    print(f"Isoko original-file match: {match:.4f} on {len(merged)} customers")
    assert match == 1.0
    assert len(merged) == 300

    sample = labeled.iloc[0]
    one_result, one_errors = predict_isoko(sample.to_frame().T, pipeline, allow_imputation=False)
    assert not one_errors, one_errors
    assert int(one_result.iloc[0]["KMeans_Cluster"]) == int(sample["KMeans_Cluster"])
    print("Isoko single-record assignment matches notebook label:", sample["CustomerID"], int(sample["KMeans_Cluster"]))

    bad = sample.to_frame().T.copy()
    bad["Age"] = None
    _, bad_errors = predict_isoko(bad, pipeline, allow_imputation=False)
    assert bad_errors, "Incomplete Isoko form should be rejected"
    print("Isoko incomplete form rejected")


def test_health() -> None:
    pipeline = load_health_pipeline()
    raw = pd.read_csv(ROOT / "data" / "rwanda_health_facility_monthly_simulated.csv")
    labeled = pd.read_csv(ROOT / "data" / "healthcare_labeled.csv")
    result, errors = predict_health(raw, pipeline, allow_imputation=True)
    assert not errors, errors
    merged = result.merge(
        labeled[["Facility_ID", "Month", "Cluster"]],
        on=["Facility_ID", "Month"],
        suffixes=("_pred", "_true"),
    )
    match = (merged["Cluster_pred"] == merged["Cluster_true"]).mean()
    print(f"Healthcare original-file match: {match:.4f} on {len(merged)} records")
    assert match == 1.0
    assert len(merged) == 600

    sample = labeled.iloc[0]
    one_result, one_errors = predict_health(sample.to_frame().T, pipeline, allow_imputation=False)
    assert not one_errors, one_errors
    assert int(one_result.iloc[0]["Cluster"]) == int(sample["Cluster"])
    print("Healthcare single-record assignment matches notebook label:", sample["Facility_ID"], int(sample["Month"]), int(sample["Cluster"]))

    bad = sample.to_frame().T.copy()
    bad["Outpatient_Visits"] = None
    _, bad_errors = predict_health(bad, pipeline, allow_imputation=False)
    assert bad_errors, "Incomplete healthcare form should be rejected"
    print("Healthcare incomplete form rejected")


if __name__ == "__main__":
    test_isoko()
    test_health()
    print("All pipeline tests passed.")
