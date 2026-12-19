"""Shared Streamlit layout helpers."""

from __future__ import annotations

import streamlit as st

CUSTOM_CSS = """
<style>
    .stApp { background-color: #EEF3F8; }
    [data-testid="stSidebar"],
    [data-testid="stSidebarCollapsedControl"],
    [data-testid="collapsedControl"] { display: none !important; }
    [data-testid="stHeader"] {
        background: #EEF3F8 !important;
        height: 3.6rem;
    }
    [data-testid="stDecoration"] { display: none !important; }
    .block-container {
        padding-top: 4.4rem !important;
        padding-bottom: 2rem;
        max-width: 1200px;
    }
    .hero {
        background: linear-gradient(135deg, #0B1F3A 0%, #1D4E89 58%, #0F766E 100%);
        color: white;
        padding: 1.6rem 1.8rem 1.45rem 1.8rem;
        border-radius: 18px;
        margin-bottom: 1.15rem;
        box-shadow: 0 12px 28px rgba(11, 31, 58, 0.16);
    }
    .hero .hero-kicker {
        font-size: 0.78rem;
        font-weight: 800;
        letter-spacing: 0.08em;
        text-transform: uppercase;
        opacity: 0.86;
        margin-bottom: 0.35rem;
    }
    .hero h1 {
        color: white;
        margin: 0;
        font-size: clamp(1.2rem, 2.5vw, 1.95rem);
        line-height: 1.25;
    }
    .hero p {
        margin: 0.55rem 0 0 0;
        color: #E8EEF6;
        font-size: 1rem;
    }
    .howto {
        background: white;
        border: 1px solid #D5DEE8;
        border-radius: 14px;
        padding: 0.95rem 1.1rem;
        margin-bottom: 1.2rem;
        color: #1A2332;
    }
    .howto strong { color: #0B1F3A; }
    .trained-banner {
        background: #DCFCE7;
        border: 2px solid #15803D;
        border-radius: 14px;
        padding: 1rem 1.15rem;
        margin: 0.2rem 0 1rem 0;
        color: #14532D;
    }
    .trained-banner .trained-kicker {
        font-size: 0.78rem;
        font-weight: 800;
        letter-spacing: 0.06em;
        text-transform: uppercase;
        margin-bottom: 0.2rem;
    }
    .trained-banner .trained-title {
        font-size: clamp(1.2rem, 2.4vw, 1.6rem);
        font-weight: 800;
        line-height: 1.25;
        margin: 0;
    }
    .trained-banner .trained-match {
        font-size: 1.05rem;
        font-weight: 700;
        margin: 0.25rem 0 0 0;
    }
    .project-card {
        background: white;
        border: 1px solid #D5DEE8;
        border-radius: 16px;
        padding: 1.35rem 1.25rem 1.15rem 1.25rem;
        min-height: 210px;
        box-shadow: 0 8px 20px rgba(11, 31, 58, 0.08);
        margin-bottom: 0.7rem;
    }
    .project-card-1 { border-top: 8px solid #1D4E89; background: linear-gradient(180deg, #F4F8FC 0%, #FFFFFF 100%); }
    .project-card-2 { border-top: 8px solid #0F766E; background: linear-gradient(180deg, #F2FBFA 0%, #FFFFFF 100%); }
    .project-kicker {
        color: #1D4E89;
        font-weight: 700;
        letter-spacing: 0.04em;
        text-transform: uppercase;
        font-size: 0.82rem;
        margin-bottom: 0.45rem;
    }
    .project-card-2 .project-kicker { color: #0F766E; }
    .project-card h2 {
        color: #0B1F3A;
        margin: 0 0 0.55rem 0;
        font-size: clamp(1.15rem, 2vw, 1.45rem);
        line-height: 1.3;
    }
    .project-card p {
        color: #475569;
        margin: 0 0 0.7rem 0;
        font-size: 0.96rem;
        line-height: 1.45;
    }
    .chip-row { display: flex; flex-wrap: wrap; gap: 0.4rem; }
    .chip {
        background: #E8EEF6;
        color: #0B1F3A;
        border-radius: 999px;
        padding: 0.18rem 0.65rem;
        font-size: 0.78rem;
        font-weight: 700;
    }
    .project-card-2 .chip { background: #D8F3EE; color: #0F766E; }
    .test-head {
        border-radius: 12px;
        padding: 1rem 1.1rem;
        margin: 0 0 1rem 0;
    }
    .test-head .test-kicker {
        font-size: 0.8rem;
        font-weight: 800;
        letter-spacing: 0.06em;
        text-transform: uppercase;
        margin-bottom: 0.25rem;
    }
    .test-head h3 { margin: 0 0 0.25rem 0; font-size: 1.35rem; }
    .test-head p { margin: 0; font-size: 0.98rem; color: #334155; }
    .test-model { background: #DCEBFA; border-left: 8px solid #1D4E89; }
    .test-model .test-kicker, .test-model h3 { color: #1D4E89; }
    .test-record { background: #D8F3EE; border-left: 8px solid #0F766E; }
    .test-record .test-kicker, .test-record h3 { color: #0F766E; }
    .test-csv { background: #FDE8D0; border-left: 8px solid #C2410C; }
    .test-csv .test-kicker, .test-csv h3 { color: #C2410C; }
    .result-box {
        background: #DCFCE7;
        border: 2px solid #15803D;
        border-radius: 12px;
        padding: 0.95rem 1.05rem;
        margin: 0.9rem 0;
        color: #14532D;
        font-weight: 800;
        font-size: 1.05rem;
    }
    .action-box {
        background: #F8FAFC;
        border: 1px solid #D5DEE8;
        border-radius: 12px;
        padding: 0.9rem 1rem;
        margin: 0.7rem 0 0.9rem 0;
        color: #1A2332;
    }
    .action-box strong { color: #0B1F3A; }
    .project-heading {
        color: #0B1F3A;
        font-size: clamp(1.1rem, 2.2vw, 1.55rem);
        font-weight: 700;
        padding-top: 0.45rem;
    }
    div[data-testid="stMetric"] {
        background: white;
        border: 1px solid #D5DEE8;
        border-radius: 12px;
        padding: 0.7rem 0.85rem;
        box-shadow: 0 2px 8px rgba(11, 31, 58, 0.05);
    }
    .st-key-panel_model,
    .st-key-panel_record,
    .st-key-panel_csv {
        background: #FFFFFF !important;
        border-radius: 16px !important;
        padding: 0.85rem 1rem 1.1rem 1rem !important;
        margin: 0 0 1.35rem 0 !important;
        box-shadow: 0 8px 22px rgba(11, 31, 58, 0.08) !important;
    }
    .st-key-panel_model { border: 2px solid #1D4E89 !important; }
    .st-key-panel_record { border: 2px solid #0F766E !important; }
    .st-key-panel_csv { border: 2px solid #C2410C !important; }
    .st-key-back_to_projects button {
        background: #111111 !important;
        color: #FFFFFF !important;
        border: 1px solid #111111 !important;
        font-weight: 800 !important;
        min-height: 2.7rem !important;
    }
    .st-key-open_isoko button {
        background: #1D4E89 !important;
        color: #FFFFFF !important;
        border: 1px solid #1D4E89 !important;
        font-weight: 800 !important;
        min-height: 2.8rem !important;
    }
    .st-key-open_health button {
        background: #0F766E !important;
        color: #FFFFFF !important;
        border: 1px solid #0F766E !important;
        font-weight: 800 !important;
        min-height: 2.8rem !important;
    }
    button[kind="primary"],
    button[data-testid="stBaseButton-primary"] {
        background: #0F766E !important;
        color: #FFFFFF !important;
        border: 1px solid #0F766E !important;
        font-weight: 800 !important;
        font-size: 1.05rem !important;
        min-height: 3rem !important;
        border-radius: 12px !important;
        box-shadow: 0 6px 14px rgba(15, 118, 110, 0.28) !important;
    }
    @media (max-width: 768px) {
        .block-container { padding-top: 4.2rem !important; padding-left: 0.8rem; padding-right: 0.8rem; }
        .hero { padding: 1.1rem 1rem; border-radius: 12px; }
        .project-card { min-height: auto; }
        div[data-testid="stHorizontalBlock"] { flex-wrap: wrap; }
    }
</style>
"""


def apply_page_style() -> None:
    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


def hero(title: str, subtitle: str) -> None:
    st.markdown(
        f"""
        <div class="hero">
            <div class="hero-kicker">One Streamlit testing site · two unsupervised projects</div>
            <h1>{title}</h1>
            <p>{subtitle}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def how_to_test() -> None:
    st.markdown(
        """
        <div class="howto">
            <strong>How to test:</strong>
            Open the app, choose a project card, change a record and click <strong>Test this record</strong>,
            then use <strong>Back</strong> to choose the other project.
        </div>
        """,
        unsafe_allow_html=True,
    )


def project_card(kind: str, kicker: str, title: str, body: str, chips: list[str]) -> None:
    chip_html = "".join(f'<span class="chip">{chip}</span>' for chip in chips)
    st.markdown(
        f"""
        <div class="project-card project-card-{kind}">
            <div class="project-kicker">{kicker}</div>
            <h2>{title}</h2>
            <p>{body}</p>
            <div class="chip-row">{chip_html}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def test_section(kind: str, number: str, title: str, comment: str) -> None:
    st.markdown(
        f"""
        <div class="test-head test-{kind}">
            <div class="test-kicker">{number}</div>
            <h3>{title}</h3>
            <p>{comment}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def test_panel(kind: str):
    return st.container(border=True, key=f"panel_{kind}")


def trained_banner(matched: int, total: int, ok: bool) -> None:
    status = "Trained" if ok else "Check failed"
    match = f"Notebook match: {matched}/{total}" if ok else f"Notebook match failed: {matched}/{total}"
    st.markdown(
        f"""
        <div class="trained-banner">
            <div class="trained-kicker">This deployed model</div>
            <div class="trained-title">{status}</div>
            <div class="trained-match">{match}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def result_box(cluster: int | str, segment: str) -> None:
    st.markdown(
        f'<div class="result-box">Result: Cluster {cluster} · {segment}</div>',
        unsafe_allow_html=True,
    )


def action_box(characteristics: str, action: str) -> None:
    st.markdown(
        f"""
        <div class="action-box">
            <div><strong>What this cluster looks like:</strong> {characteristics}</div>
            <div style="margin-top:0.45rem;"><strong>Recommended action:</strong> {action}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
