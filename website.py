"""The full interactive website, shown inside the app (the same site as the standalone version)."""
import base64
import zlib

import streamlit as st

from utils import page_path

try:
    import site_bundle
except ImportError:
    st.error("site_bundle.py is missing. Upload it next to app.py, then reboot the app.")
    st.stop()

# This page is full-bleed: the site fills the window under a slim row of links.
st.markdown(
    """<style>
    .block-container {padding:6px 0 0 !important; max-width:100% !important;}
    [data-testid="stHorizontalBlock"] {padding:0 16px;}
    iframe {border:0; display:block; width:100% !important; height:calc(100vh - 125px) !important; min-height:560px;}
    </style>""",
    unsafe_allow_html=True,
)

cols = st.columns([1.5, 1, 1, 1, 1, 1, 1])
cols[0].caption("Explore the analysis →")
for col, (page, label) in zip(cols[1:], [("findings", "Findings"), ("overview", "Dashboard"), ("standings", "Standings"),
                                          ("drivers", "Drivers"), ("races", "Races"), ("sql_lab", "SQL Lab")]):
    col.page_link(page_path(page), label=label)

html = zlib.decompress(base64.b64decode(site_bundle.HTML)).decode("utf-8")
try:  # newer Streamlit
    st.iframe(html, width="stretch", height=800)
except Exception:  # older Streamlit
    import streamlit.components.v1 as components

    components.html(html, height=800, scrolling=True)
