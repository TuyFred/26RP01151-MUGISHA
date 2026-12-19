"""Reproduce the notebook pipelines and save deployment artefacts."""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "2")

import joblib
import numpy as np
import pandas as pd
from sklearn.cluster import AgglomerativeClustering, KMeans
from sklearn.decomposition import PCA
from sklearn.metrics import adjusted_rand_score, silhouette_score

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from utils.constants import HEALTH_FEATURES, ISOKO_FEATURES
from utils.health_processing import clean_health_training, fit_health_scaler, scale_health_features
from utils.isoko_processing import clean_isoko_training, fit_isoko_scaler, scale_isoko_features
from utils.paths import DATA_DIR, MODELS_DIR


def train_isoko() -> dict:
    raw = pd.read_csv(DATA_DIR / "isoko_customers.csv")
    df, notes = clean_isoko_training(raw)
    scaler = fit_isoko_scaler(df)
    X = scale_isoko_features(df, scaler)

    kmeans = KMeans(n_clusters=4, random_state=42, n_init=10)
    labels = kmeans.fit_predict(X)
    hierarchical = AgglomerativeClustering(n_clusters=4, linkage="ward")
    hier_labels = hierarchical.fit_predict(X)
    pca = PCA()
    pca.fit(X)
    pca_2d = PCA(n_components=2)
    coords = pca_2d.fit_transform(X)

    df = df.copy()
    df["KMeans_Cluster"] = labels
    df["HC_Cluster"] = hier_labels
    df["PC1"] = coords[:, 0]
    df["PC2"] = coords[:, 1]

    expected_sizes = {0: 63, 1: 87, 2: 60, 3: 90}
    sizes = pd.Series(labels).value_counts().sort_index().astype(int).to_dict()
    metrics = {
        "n_customers": int(len(df)),
        "cluster_sizes": sizes,
        "silhouette": float(silhouette_score(X, labels)),
        "hierarchical_ari": float(adjusted_rand_score(labels, hier_labels)),
        "pca_explained_variance_ratio": pca.explained_variance_ratio_.tolist(),
        "pca_two_components": float(pca.explained_variance_ratio_[:2].sum()),
        "label_match_with_notebook": sizes == expected_sizes,
        "notes": notes,
    }
    artefact = {
        "project": "isoko",
        "features": ISOKO_FEATURES,
        "scaler": scaler,
        "kmeans": kmeans,
        "pca": pca,
        "pca_2d": pca_2d,
        "preprocessing": {
            "medians": notes["medians"],
            "gender_mode": notes["gender_mode"],
            "district_mode": notes["district_mode"],
        },
        "metrics": metrics,
        "source": "Question1.isoko_supermarket.ipynb",
    }
    MODELS_DIR.mkdir(parents=True, exist_ok=True)
    joblib.dump(artefact, MODELS_DIR / "isoko_pipeline.joblib")
    df.to_csv(DATA_DIR / "isoko_labeled.csv", index=False)
    return metrics


def train_health() -> dict:
    raw = pd.read_csv(DATA_DIR / "rwanda_health_facility_monthly_simulated.csv")
    df, notes = clean_health_training(raw)
    scaler = fit_health_scaler(df)
    X = scale_health_features(df, scaler)

    k_values = range(2, 7)
    silhouettes = []
    for k in k_values:
        model = KMeans(n_clusters=k, random_state=42, n_init=10)
        labels_k = model.fit_predict(X)
        silhouettes.append(float(silhouette_score(X, labels_k)))
    best_k = list(k_values)[int(np.argmax(silhouettes))]

    kmeans = KMeans(n_clusters=best_k, random_state=42, n_init=10)
    labels = kmeans.fit_predict(X)
    hierarchical = AgglomerativeClustering(n_clusters=best_k, linkage="ward")
    hier_labels = hierarchical.fit_predict(X)
    pca = PCA()
    pca.fit(X)
    pca_2d = PCA(n_components=2)
    coords = pca_2d.fit_transform(X)

    df = df.copy()
    df["Cluster"] = labels
    df["Hierarchical_Cluster"] = hier_labels
    df["PC1"] = coords[:, 0]
    df["PC2"] = coords[:, 1]

    expected_sizes = {0: 369, 1: 231}
    sizes = pd.Series(labels).value_counts().sort_index().astype(int).to_dict()
    metrics = {
        "n_records": int(len(df)),
        "selected_k": int(best_k),
        "silhouette_by_k": dict(zip([int(k) for k in k_values], [round(s, 3) for s in silhouettes])),
        "cluster_sizes": sizes,
        "silhouette": float(silhouette_score(X, labels)),
        "hierarchical_ari": float(adjusted_rand_score(labels, hier_labels)),
        "pca_explained_variance_ratio": pca.explained_variance_ratio_.tolist(),
        "pca_two_components": float(pca.explained_variance_ratio_[:2].sum()),
        "label_match_with_notebook": best_k == 2 and sizes == expected_sizes,
        "notes": notes,
    }
    artefact = {
        "project": "healthcare",
        "features": HEALTH_FEATURES,
        "scaler": scaler,
        "kmeans": kmeans,
        "pca": pca,
        "pca_2d": pca_2d,
        "preprocessing": {"medians": notes["medians"]},
        "metrics": metrics,
        "source": "Question2.rwanda_healthcare_clustering.ipynb",
    }
    joblib.dump(artefact, MODELS_DIR / "health_pipeline.joblib")
    df.to_csv(DATA_DIR / "healthcare_labeled.csv", index=False)
    return metrics


def main() -> None:
    isoko = train_isoko()
    health = train_health()
    summary = {"isoko": isoko, "healthcare": health}
    (MODELS_DIR / "training_summary.json").write_text(json.dumps(summary, indent=2, default=str), encoding="utf-8")
    print(json.dumps(summary, indent=2, default=str))
    if not isoko.get("label_match_with_notebook"):
        raise SystemExit("Isoko labels do not match the original notebook output.")
    if not health.get("label_match_with_notebook"):
        raise SystemExit("Healthcare labels do not match the original notebook output.")
    print("Training complete. Labels match the original notebooks.")


if __name__ == "__main__":
    main()
