import streamlit as st

from src.dashboard import (
    show_control_library,
    show_executive_dashboard,
    show_framework_dashboard,
    show_framework_mapper,
)
from src.data_loader import (
    load_controls,
    load_crosswalk_mappings,
    load_frameworks,
    load_progress_history,
)

st.set_page_config(
    page_title="Framework Mapping Compliance Tracker",
    page_icon=":bar_chart:",
    layout="wide",
)

st.title("Framework Mapping Compliance Tracker")
st.caption("Phase 1 MVP: normalized risk posture, framework certification readiness, audit controls, and framework-to-NIST mapping.")

frameworks = load_frameworks()
controls = load_controls()
mappings = load_crosswalk_mappings()
progress_history = load_progress_history()

if "selected_framework_id" not in st.session_state:
    st.session_state.selected_framework_id = "nist_sp_800_53"

st.sidebar.header("Navigation")
page = st.sidebar.radio(
    "Dashboard page",
    options=["Executive dashboard", "Framework dashboard", "Control library", "Framework mapper"],
)

if page == "Executive dashboard":
    show_executive_dashboard(frameworks, controls, mappings, progress_history)
elif page == "Framework dashboard":
    show_framework_dashboard(frameworks, controls, mappings, progress_history)
elif page == "Control library":
    show_control_library(frameworks, controls, mappings)
else:
    show_framework_mapper(frameworks, controls, mappings)
