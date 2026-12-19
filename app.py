"""26RP01151 MUGISHA — UNSUPERVISED MACHINE LEARNING.

Choose a project card, test the trained model, then go back to choose the other project.
"""

import streamlit as st

from utils.constants import APP_TITLE
from utils.testing import render_health_tester, render_isoko_tester
from utils.ui import apply_page_style, hero, project_card

st.set_page_config(
    page_title=APP_TITLE,
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="collapsed",
)

apply_page_style()

if "selected_project" not in st.session_state:
    st.session_state.selected_project = None

project = st.session_state.selected_project

if project is None:
    st.markdown(
        """
        <style>
            .stApp { background-color: #ECFDF3 !important; }
            [data-testid="stHeader"] { background: #ECFDF3 !important; }
        </style>
        """,
        unsafe_allow_html=True,
    )
    hero(APP_TITLE)
    left, right = st.columns(2, gap="large")
    with left:
        project_card("1", "Project 1", "Isoko Customer Segmentation")
        if st.button("Open Project 1", key="open_isoko", width="stretch"):
            st.session_state.selected_project = "isoko"
            st.rerun()
    with right:
        project_card("2", "Project 2", "Rwanda Healthcare Facility Clustering")
        if st.button("Open Project 2", key="open_health", width="stretch"):
            st.session_state.selected_project = "health"
            st.rerun()
else:
    top_left, top_right = st.columns([1, 5])
    with top_left:
        if st.button("Back", key="back_to_projects", width="stretch"):
            st.session_state.selected_project = None
            st.rerun()
    with top_right:
        title = (
            "Project 1 · Isoko Customer Segmentation"
            if project == "isoko"
            else "Project 2 · Rwanda Healthcare Facility Clustering"
        )
        st.markdown(f"<div class='project-heading'>{title}</div>", unsafe_allow_html=True)

    if project == "isoko":
        render_isoko_tester()
    else:
        render_health_tester()
