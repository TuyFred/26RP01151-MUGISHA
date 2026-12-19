"""Model-testing views for both unsupervised projects."""

from __future__ import annotations

from typing import Any

import pandas as pd
import streamlit as st

from utils.constants import (
    DISTRICT_OPTIONS,
    GENDER_OPTIONS,
    HEALTH_CLUSTER_NAMES,
    HEALTH_CLUSTER_TRAITS,
    HEALTH_COLORS,
    HEALTH_DISCLOSURE,
    HEALTH_FEATURES,
    HEALTH_REPORT,
    ISOKO_CLUSTER_NAMES,
    ISOKO_CLUSTER_TRAITS,
    ISOKO_COLORS,
    ISOKO_DISCLOSURE,
    ISOKO_FEATURES,
    ISOKO_REPORT,
    MONTH_OPTIONS,
)
from utils.loaders import (
    get_health_labeled,
    get_health_pipeline,
    get_health_raw,
    get_isoko_labeled,
    get_isoko_pipeline,
    get_isoko_raw,
)
from utils.prediction import predict_health, predict_isoko, profile_comparison
from utils.ui import action_box, result_box, test_panel, test_section, trained_banner
from utils.visualization import cluster_size_bar, comparison_bar, pca_scatter


@st.cache_data(show_spinner=False)
def verify_isoko_training() -> dict[str, Any]:
    pipeline = get_isoko_pipeline()
    raw = get_isoko_raw()
    labeled = get_isoko_labeled()
    result, errors = predict_isoko(raw, pipeline, allow_imputation=True)
    if errors or result is None:
        return {"ok": False, "errors": errors, "matched": 0, "total": 0}
    merged = result.merge(
        labeled[["CustomerID", "KMeans_Cluster"]],
        on="CustomerID",
        suffixes=("_pred", "_true"),
    )
    matched = int((merged["KMeans_Cluster_pred"] == merged["KMeans_Cluster_true"]).sum())
    return {
        "ok": matched == len(merged) and len(merged) == ISOKO_REPORT["unique_customers"],
        "errors": [],
        "matched": matched,
        "total": int(len(merged)),
    }


@st.cache_data(show_spinner=False)
def verify_health_training() -> dict[str, Any]:
    pipeline = get_health_pipeline()
    raw = get_health_raw()
    labeled = get_health_labeled()
    result, errors = predict_health(raw, pipeline, allow_imputation=True)
    if errors or result is None:
        return {"ok": False, "errors": errors, "matched": 0, "total": 0}
    keys = ["Facility_ID", "Month"]
    merged = result.merge(
        labeled[keys + ["Cluster"]],
        on=keys,
        suffixes=("_pred", "_true"),
    )
    matched = int((merged["Cluster_pred"] == merged["Cluster_true"]).sum())
    return {
        "ok": matched == len(merged) and len(merged) == HEALTH_REPORT["original_rows"],
        "errors": [],
        "matched": matched,
        "total": int(len(merged)),
    }


def _cluster_legend(names: dict[int, str], traits: dict[int, str]) -> None:
    for cluster, name in names.items():
        st.markdown(f"**Cluster {cluster} · {name}** — {traits[cluster]}")


def render_isoko_tester() -> None:
    pipeline = get_isoko_pipeline()
    labeled = get_isoko_labeled()
    raw = get_isoko_raw()
    check = verify_isoko_training()
    trained_banner(check["matched"], check["total"], check["ok"])
    st.caption(ISOKO_DISCLOSURE)

    with test_panel("model"):
        test_section("model", "Test 1", "This deployed model", "See if this deployed model matches the notebook.")
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("This deployed model", "Trained" if check["ok"] else "Check failed")
        c2.metric("K-Means", f"k = {ISOKO_REPORT['n_clusters']}")
        c3.metric("Silhouette", f"{ISOKO_REPORT['silhouette']:.3f}")
        c4.metric("Notebook match", f"{check['matched']}/{check['total']}")
        if check["ok"]:
            st.success(f"Notebook match: {check['matched']}/{check['total']}")
        else:
            st.error("Notebook match failed.")
            for err in check.get("errors") or []:
                st.error(err)
        left, right = st.columns([1.05, 1])
        with left:
            st.plotly_chart(
                cluster_size_bar(labeled["KMeans_Cluster"], ISOKO_CLUSTER_NAMES, ISOKO_COLORS, "Customers per cluster"),
                width="stretch",
            )
        with right:
            st.plotly_chart(
                pca_scatter(labeled, "KMeans_Cluster", ISOKO_CLUSTER_NAMES, ISOKO_COLORS, "Notebook clusters in PCA space"),
                width="stretch",
            )
        profile = labeled.groupby("KMeans_Cluster")[ISOKO_FEATURES].mean().round(1)
        profile["Size"] = labeled["KMeans_Cluster"].value_counts().sort_index()
        st.dataframe(profile, width="stretch")
        _cluster_legend(ISOKO_CLUSTER_NAMES, ISOKO_CLUSTER_TRAITS)

    with test_panel("record"):
        test_section("record", "Test 2", "One record", "Change the values, then click Test this record.")
        options = labeled["CustomerID"].astype(str).tolist()
        default_index = options.index("C239") if "C239" in options else 0
        selected = st.selectbox("Customer", options, index=default_index, key="isoko_selected_id")
        row = labeled.loc[labeled["CustomerID"].astype(str) == selected].iloc[0]
        original_cluster = int(row["KMeans_Cluster"])
        st.caption(f"Notebook: Cluster {original_cluster} · {ISOKO_CLUSTER_NAMES[original_cluster]}")

        with st.form(f"isoko_record_form_{selected}", clear_on_submit=False):
            c1, c2, c3 = st.columns(3)
            gender = c1.selectbox(
                "Gender",
                GENDER_OPTIONS,
                index=GENDER_OPTIONS.index(row["Gender"]) if row["Gender"] in GENDER_OPTIONS else 0,
            )
            district = c2.selectbox(
                "District",
                DISTRICT_OPTIONS,
                index=DISTRICT_OPTIONS.index(row["District"]) if row["District"] in DISTRICT_OPTIONS else 0,
            )
            c3.text_input("CustomerID", value=selected, disabled=True)
            age = c1.number_input("Age", min_value=1.0, max_value=120.0, value=float(row["Age"]), step=1.0)
            income = c2.number_input("MonthlyIncome_RWF", min_value=0.0, value=float(row["MonthlyIncome_RWF"]), step=1000.0)
            visits = c3.number_input("VisitsPerMonth", min_value=0.0, value=float(row["VisitsPerMonth"]), step=1.0)
            basket = c1.number_input("AvgBasket_RWF", min_value=0.0, value=float(row["AvgBasket_RWF"]), step=100.0)
            momo = c2.number_input("MoMoPayment_Percent", min_value=0.0, max_value=100.0, value=float(row["MoMoPayment_Percent"]), step=1.0)
            distance = c3.number_input("Distance_km", min_value=0.0, value=float(row["Distance_km"]), step=0.1)
            membership = c1.number_input("Membership_Months", min_value=0.0, value=float(row["Membership_Months"]), step=1.0)
            submitted = st.form_submit_button("Test this record", type="primary", width="stretch")

        reset = st.button("Reset record", key=f"isoko_reset_{selected}", width="stretch")
        current_record = pd.DataFrame(
            [
                {
                    "CustomerID": selected,
                    "Gender": gender,
                    "District": district,
                    "Age": age,
                    "MonthlyIncome_RWF": income,
                    "VisitsPerMonth": visits,
                    "AvgBasket_RWF": basket,
                    "MoMoPayment_Percent": momo,
                    "Distance_km": distance,
                    "Membership_Months": membership,
                }
            ]
        )
        if reset:
            st.session_state.pop("isoko_tested_id", None)
            st.session_state.pop("isoko_tested_record", None)
            st.rerun()
        if submitted:
            st.session_state["isoko_tested_id"] = selected
            st.session_state["isoko_tested_record"] = current_record

        if st.session_state.get("isoko_tested_id") == selected and "isoko_tested_record" in st.session_state:
            record = st.session_state["isoko_tested_record"]
        else:
            record = row.to_frame().T

        result, errors = predict_isoko(record, pipeline, allow_imputation=False)
        if errors:
            for err in errors:
                st.error(err)
        else:
            pred = result.iloc[0]
            pred_cluster = int(pred["KMeans_Cluster"])
            pred_name = str(pred["Segment"])
            result_box(pred_cluster, pred_name)
            r1, r2, r3 = st.columns(3)
            r1.metric("Predicted cluster", pred_cluster)
            r2.metric("Segment", pred_name)
            r3.metric("Distance to centre", f"{float(pred['Distance_to_Center']):.2f}")
            action_box(str(pred["Characteristics"]), str(pred["Recommended_Action"]))
            comparison = profile_comparison(pred, profile, pred_cluster, ISOKO_FEATURES)
            st.dataframe(comparison, width="stretch", hide_index=True)
            chart_left, chart_right = st.columns(2)
            with chart_left:
                st.plotly_chart(comparison_bar(comparison, "This record vs cluster average"), width="stretch")
            with chart_right:
                st.plotly_chart(
                    pca_scatter(
                        labeled,
                        "KMeans_Cluster",
                        ISOKO_CLUSTER_NAMES,
                        ISOKO_COLORS,
                        "Where this record sits",
                        highlight=pred,
                    ),
                    width="stretch",
                )

    with test_panel("csv"):
        test_section("csv", "Test 3", "CSV upload", "Upload a file to test many records.")
        st.download_button(
            "Sample CSV",
            raw.head(8).to_csv(index=False).encode("utf-8"),
            file_name="isoko_sample.csv",
            mime="text/csv",
        )
        uploaded = st.file_uploader("Upload CSV", type=["csv"], key="isoko_upload")
        if uploaded is not None:
            try:
                incoming = pd.read_csv(uploaded)
            except Exception as exc:
                st.error(f"CSV error: {exc}")
            else:
                bulk, bulk_errors = predict_isoko(incoming, pipeline, allow_imputation=True)
                if bulk_errors:
                    for err in bulk_errors:
                        st.error(err)
                else:
                    show_cols = [c for c in ["CustomerID", "KMeans_Cluster", "Segment", *ISOKO_FEATURES] if c in bulk.columns]
                    st.dataframe(bulk[show_cols], width="stretch", hide_index=True)
                    st.download_button(
                        "Download results",
                        bulk.to_csv(index=False).encode("utf-8"),
                        file_name="isoko_segmentation_results.csv",
                        mime="text/csv",
                    )


def render_health_tester() -> None:
    pipeline = get_health_pipeline()
    labeled = get_health_labeled()
    raw = get_health_raw()
    check = verify_health_training()
    trained_banner(check["matched"], check["total"], check["ok"])
    st.caption(HEALTH_DISCLOSURE)

    with test_panel("model"):
        test_section("model", "Test 1", "This deployed model", "See if this deployed model matches the notebook.")
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("This deployed model", "Trained" if check["ok"] else "Check failed")
        c2.metric("K-Means", f"k = {HEALTH_REPORT['n_clusters']}")
        c3.metric("Silhouette", f"{HEALTH_REPORT['silhouette']:.3f}")
        c4.metric("Notebook match", f"{check['matched']}/{check['total']}")
        if check["ok"]:
            st.success(f"Notebook match: {check['matched']}/{check['total']}")
        else:
            st.error("Notebook match failed.")
            for err in check.get("errors") or []:
                st.error(err)
        left, right = st.columns([1.05, 1])
        with left:
            st.plotly_chart(
                cluster_size_bar(labeled["Cluster"], HEALTH_CLUSTER_NAMES, HEALTH_COLORS, "Facility-months per cluster"),
                width="stretch",
            )
        with right:
            st.plotly_chart(
                pca_scatter(labeled, "Cluster", HEALTH_CLUSTER_NAMES, HEALTH_COLORS, "Notebook clusters in PCA space"),
                width="stretch",
            )
        profile = labeled.groupby("Cluster")[HEALTH_FEATURES].mean().round(1)
        profile["Size"] = labeled["Cluster"].value_counts().sort_index()
        st.dataframe(profile, width="stretch")
        _cluster_legend(HEALTH_CLUSTER_NAMES, HEALTH_CLUSTER_TRAITS)

    with test_panel("record"):
        test_section("record", "Test 2", "One record", "Change the values, then click Test this record.")
        labeled = labeled.copy()
        labeled["record_id"] = labeled["Facility_ID"].astype(str) + " · Month " + labeled["Month"].astype(int).astype(str)
        options = labeled["record_id"].tolist()
        default_index = options.index("HC001 · Month 1") if "HC001 · Month 1" in options else 0
        selected = st.selectbox("Facility-month", options, index=default_index, key="health_selected_id")
        row = labeled.loc[labeled["record_id"] == selected].iloc[0]
        original_cluster = int(row["Cluster"])
        st.caption(f"Notebook: Cluster {original_cluster} · {HEALTH_CLUSTER_NAMES[original_cluster]}")

        with st.form(f"health_record_form_{selected}", clear_on_submit=False):
            c1, c2, c3 = st.columns(3)
            c1.text_input("Facility_ID", value=str(row["Facility_ID"]), disabled=True)
            month = c2.selectbox(
                "Month",
                MONTH_OPTIONS,
                index=MONTH_OPTIONS.index(int(row["Month"])) if int(row["Month"]) in MONTH_OPTIONS else 0,
            )
            outpatient = c3.number_input("Outpatient_Visits", min_value=0.0, value=float(row["Outpatient_Visits"]), step=1.0)
            maternal = c1.number_input("Maternal_Visits", min_value=0.0, value=float(row["Maternal_Visits"]), step=1.0)
            immun = c2.number_input("Immunization_Visits", min_value=0.0, value=float(row["Immunization_Visits"]), step=1.0)
            malaria = c3.number_input("Malaria_Cases", min_value=0.0, value=float(row["Malaria_Cases"]), step=1.0)
            respiratory = c1.number_input("Respiratory_Cases", min_value=0.0, value=float(row["Respiratory_Cases"]), step=1.0)
            stockout = c2.number_input("Medicine_Stockout_Days", min_value=0.0, max_value=31.0, value=float(row["Medicine_Stockout_Days"]), step=0.1)
            submitted = st.form_submit_button("Test this record", type="primary", width="stretch")

        reset = st.button("Reset record", key=f"health_reset_{selected}", width="stretch")
        current_record = pd.DataFrame(
            [
                {
                    "Facility_ID": row["Facility_ID"],
                    "Month": month,
                    "Outpatient_Visits": outpatient,
                    "Maternal_Visits": maternal,
                    "Immunization_Visits": immun,
                    "Malaria_Cases": malaria,
                    "Respiratory_Cases": respiratory,
                    "Medicine_Stockout_Days": stockout,
                }
            ]
        )
        if reset:
            st.session_state.pop("health_tested_id", None)
            st.session_state.pop("health_tested_record", None)
            st.rerun()
        if submitted:
            st.session_state["health_tested_id"] = selected
            st.session_state["health_tested_record"] = current_record

        if st.session_state.get("health_tested_id") == selected and "health_tested_record" in st.session_state:
            record = st.session_state["health_tested_record"]
        else:
            record = row.to_frame().T

        result, errors = predict_health(record, pipeline, allow_imputation=False)
        if errors:
            for err in errors:
                st.error(err)
        else:
            pred = result.iloc[0]
            pred_cluster = int(pred["Cluster"])
            pred_name = str(pred["Segment"])
            result_box(pred_cluster, pred_name)
            r1, r2, r3 = st.columns(3)
            r1.metric("Predicted cluster", pred_cluster)
            r2.metric("Group", pred_name)
            r3.metric("Distance to centre", f"{float(pred['Distance_to_Center']):.2f}")
            action_box(str(pred["Characteristics"]), str(pred["Recommended_Action"]))
            comparison = profile_comparison(pred, profile, pred_cluster, HEALTH_FEATURES)
            st.dataframe(comparison, width="stretch", hide_index=True)
            chart_left, chart_right = st.columns(2)
            with chart_left:
                st.plotly_chart(comparison_bar(comparison, "This record vs cluster average"), width="stretch")
            with chart_right:
                st.plotly_chart(
                    pca_scatter(
                        labeled,
                        "Cluster",
                        HEALTH_CLUSTER_NAMES,
                        HEALTH_COLORS,
                        "Where this record sits",
                        highlight=pred,
                    ),
                    width="stretch",
                )

    with test_panel("csv"):
        test_section("csv", "Test 3", "CSV upload", "Upload a file to test many records.")
        st.download_button(
            "Sample CSV",
            raw.head(8).to_csv(index=False).encode("utf-8"),
            file_name="healthcare_sample.csv",
            mime="text/csv",
        )
        uploaded = st.file_uploader("Upload CSV", type=["csv"], key="health_upload")
        if uploaded is not None:
            try:
                incoming = pd.read_csv(uploaded)
            except Exception as exc:
                st.error(f"CSV error: {exc}")
            else:
                bulk, bulk_errors = predict_health(incoming, pipeline, allow_imputation=True)
                if bulk_errors:
                    for err in bulk_errors:
                        st.error(err)
                else:
                    show_cols = [c for c in ["Facility_ID", "Month", "Cluster", "Segment", *HEALTH_FEATURES] if c in bulk.columns]
                    st.dataframe(bulk[show_cols], width="stretch", hide_index=True)
                    st.download_button(
                        "Download results",
                        bulk.to_csv(index=False).encode("utf-8"),
                        file_name="healthcare_clustering_results.csv",
                        mime="text/csv",
                    )
