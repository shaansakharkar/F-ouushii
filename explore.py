"""Explore: one place for standings, drivers, teams, races, comparisons and extra charts."""
import runpy
from pathlib import Path

import streamlit as st

from utils import heading

HERE = Path(__file__).parent
SECTIONS = {
    "Standings": ("standings", "Who finished where"),
    "Drivers": ("drivers", "One driver's season"),
    "Teams": ("teams", "One team's season"),
    "Races": ("races", "One race in detail"),
    "Compare": ("compare", "Two drivers side by side"),
    "More charts": ("insights", "Extra charts"),
}

heading("Explore", "Choose what you want to look at, then use the controls on the page.")
choice = st.radio("I want to look at…", list(SECTIONS), horizontal=True, format_func=lambda s: f"{s}")
st.caption(SECTIONS[choice][1])
st.divider()
script = HERE / f"{SECTIONS[choice][0]}.py"
if not script.exists():
    script = HERE / "views" / f"{SECTIONS[choice][0]}.py"
runpy.run_path(str(script), run_name="__main__")
