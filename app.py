
import streamlit as st
import os
import sys
import importlib.util

# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Justice Gap Analytics - Indian Criminal Justice System",
    page_icon="⚖️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --------------------------------------------------
# CUSTOM STYLING
# --------------------------------------------------

st.markdown("""
<style>
    .main-header {
        font-size: 2.2rem;
        font-weight: 700;
        color: #1B365D;
        margin-bottom: 0px;
    }

    .sub-header {
        font-size: 1.1rem;
        color: #6C757D;
        margin-bottom: 20px;
    }

    .stMetric {
        background-color: #F8F9FA;
        padding: 10px;
        border-radius: 8px;
        border-left: 4px solid #1B365D;
    }
</style>
""", unsafe_allow_html=True)

# --------------------------------------------------
# PROJECT DIRECTORY
# --------------------------------------------------

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

sys.path.insert(0, BASE_DIR)

# --------------------------------------------------
# PAGE NAVIGATION
# --------------------------------------------------

st.sidebar.title("⚖️ Justice Gap Analytics")

st.sidebar.markdown(
    "**Identifying Procedural Bottlenecks in India's "
    "Criminal Justice System**"
)

st.sidebar.markdown("---")

pages = {
    "1. National Overview": "1_National_Overview.py",
    "2. Police Investigation": "2_Police_Investigation.py",
    "3. Courts & Justice Outcomes": "3_Courts_and_Justice.py",
    "4. Undertrials & Prisons": "4_Undertrials_and_Prisons.py",
    "5. Integrated Justice Gap": "5_Integrated_Justice_Gap.py",
    "6. Methodology & Data Sources": "6_Methodology_and_Data.py"
}

page = st.sidebar.radio(
    "Navigation Menu",
    list(pages.keys())
)

st.sidebar.markdown("---")

st.sidebar.caption(
    "Justice Gap Analytics | Research Dashboard"
)

# --------------------------------------------------
# DYNAMIC PAGE LOADER
# Supports filenames beginning with numbers
# --------------------------------------------------

def load_page(filename):

    page_path = os.path.join(
        BASE_DIR,
        "pages",
        filename
    )

    if not os.path.isfile(page_path):
        st.error(f"Page file not found: {page_path}")
        return

    try:
        spec = importlib.util.spec_from_file_location(
            "dashboard_page",
            page_path
        )

        if spec is None or spec.loader is None:
            st.error(f"Could not load page: {filename}")
            return

        module = importlib.util.module_from_spec(spec)

        spec.loader.exec_module(module)

        if not hasattr(module, "render_page"):
            st.error(
                f"The file {filename} does not contain "
                "a render_page() function."
            )
            return

        module.render_page()

    except Exception as error:
        st.error(f"Error loading {filename}")
        st.exception(error)


# --------------------------------------------------
# RENDER SELECTED PAGE
# --------------------------------------------------

load_page(pages[page])
