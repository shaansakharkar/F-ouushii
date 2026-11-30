"""Season ’25 — why was the F1 championship decided by 2 points? (Streamlit data analysis project)

Run locally:  streamlit run app.py
"""
from pathlib import Path

import streamlit as st

st.set_page_config(page_title="Season ’25 — F1 data analysis", page_icon="🏁", layout="wide")

HERE = Path(__file__).parent
PAGES = [  # (file name without .py, menu label, icon)
    ("start", "Start here", "🏁"),
    ("findings", "Findings", "💡"),
    ("explore", "Explore", "🔎"),
    ("sql_lab", "SQL Lab", "🗄️"),
    ("methods", "Data & Methods", "🧪"),
]


def find(name):
    for p in (HERE / f"{name}.py", HERE / "views" / f"{name}.py"):
        if p.exists():
            return p.relative_to(HERE).as_posix()
    return None


needed = [n for n, _, _ in PAGES] + ["utils", "theme", "analysis", "sqldb", "sql_queries"]
missing = [n for n in needed if find(n) is None]
if missing:
    st.error("Some app files are missing from the GitHub repository.")
    st.write("Missing:", [f"{n}.py" for n in missing])
    st.write("Files next to app.py:", sorted(p.name for p in HERE.iterdir() if not p.name.startswith(".")))
    st.stop()

from utils import inject_css  # noqa: E402  (must come after set_page_config)

inject_css()

pages = [st.Page(find(n), title=label, icon=icon, default=(n == "start")) for n, label, icon in PAGES]
try:
    nav = st.navigation(pages, position="hidden")  # we draw our own, clearly numbered menu below
except Exception:
    nav = st.navigation(pages)

for col, (page, (n, label, icon)) in zip(st.columns(len(pages)), zip(pages, PAGES)):
    num = "" if n == "start" else f"{PAGES.index((n, label, icon))} · "
    col.page_link(page, label=f"{num}{label}", icon=icon)

nav.run()
