"""SQL Lab: guided queries and a read-only SQL box over 76 seasons of Formula 1 history (SQLite, in memory)."""
import base64
import io
import re
import sqlite3
import time
import zlib

import pandas as pd
import plotly.express as px
import streamlit as st

from sql_queries import QUERIES
from utils import ROOT, finding, heading, show, style, text

TABLES = ["races", "circuits", "drivers", "constructors", "results", "status", "qualifying",
          "driver_standings", "constructor_standings", "seasons"]


def _table_csv(name):
    p = ROOT / "data" / "history" / f"{name}.csv"
    if p.exists():
        return p.read_text(encoding="utf-8")
    try:
        import history_bundle
        return zlib.decompress(base64.b64decode(history_bundle.CSV[name])).decode("utf-8")
    except Exception:
        return None


@st.cache_resource
def database():
    con = sqlite3.connect(":memory:", check_same_thread=False)
    for t in TABLES:
        csv = _table_csv(t)
        if csv is None:
            return None
        pd.read_csv(io.StringIO(csv), na_values=["\\N"]).to_sql(t, con, index=False)  # \N marks NULL in the source
    con.execute("PRAGMA query_only = ON")
    return con


def run_sql(sql, limit=1000):
    """Run a single read-only SELECT (or WITH ... SELECT) with a 5 second time limit."""
    s = sql.strip().rstrip(";").strip()
    if not re.match(r"(?is)^(select|with)\b", s) or ";" in s:
        raise ValueError("Only a single SELECT query is allowed.")
    con = database()
    start = time.time()
    con.set_progress_handler(lambda: 1 if time.time() - start > 5 else 0, 100000)
    try:
        return pd.read_sql_query(f"SELECT * FROM ({s}) LIMIT {int(limit)}", con)
    finally:
        con.set_progress_handler(None, 0)


con = database()
if con is None:
    st.error("The historical tables are missing. Upload history_bundle.py (or the data/history folder) next to app.py.")
    st.stop()

n_seasons = run_sql("SELECT COUNT(*) AS n FROM seasons").n[0]
n_results = run_sql("SELECT COUNT(*) AS n FROM results").n[0]
heading("SQL Lab", f"{n_seasons} seasons · {n_results:,} race results")
text("The same racing data lives in a relational database: ten linked tables covering every Grand Prix from 1950 to 2025. "
     "Here it is queried with <b>SQL</b> (SQLite) using joins, CTEs, window functions and conditional aggregation. "
     "Pick a business question, read the query, or write your own.")

tab_guided, tab_own, tab_schema = st.tabs(["Guided queries", "Write your own", "Schema"])

with tab_guided:
    titles = [q["title"] for q in QUERIES]
    q = QUERIES[titles.index(st.selectbox("Question", titles))]
    st.caption(f"SQL skills used: {q['skills']}")
    st.code(q["sql"], language="sql")
    df = run_sql(q["sql"])
    if q["chart"]:
        kind, x, y = q["chart"]
        data = df.assign(**{x: df[x].astype(str)}) if kind == "bar" else df
        fig = px.bar(data, x=x, y=y, text_auto=True) if kind == "bar" else px.line(data, x=x, y=y, markers=True)
        fig.update_traces(marker_color="#e10600") if kind == "bar" else fig.update_traces(line_color="#e10600")
        show(style(fig, 360))
    st.dataframe(df, hide_index=True, width="stretch")
    finding(q["note"](df) + (q["cross"]() if q.get("cross") else ""))

with tab_own:
    st.caption("Read-only: one SELECT (or WITH … SELECT) statement, 5 second limit, first 1,000 rows. "
               "Tables are listed on the Schema tab.")
    default = ("SELECT d.forename || ' ' || d.surname AS driver, COUNT(*) AS wins\n"
               "FROM results r JOIN drivers d ON d.driverId = r.driverId\n"
               "WHERE r.positionOrder = 1\nGROUP BY driver\nORDER BY wins DESC\nLIMIT 10")
    sql = st.text_area("Your query", default, height=170)
    if st.button("Run query", type="primary"):
        try:
            out = run_sql(sql)
            st.dataframe(out, hide_index=True, width="stretch")
            st.caption(f"{len(out)} rows")
            st.download_button("Download CSV", out.to_csv(index=False), "query_result.csv", "text/csv")
        except Exception as e:
            st.error(f"{type(e).__name__}: {e}")

with tab_schema:
    for t in TABLES:
        info = run_sql(f"SELECT * FROM pragma_table_info('{t}')")
        rows = run_sql(f"SELECT COUNT(*) AS n FROM {t}").n[0]
        with st.expander(f"{t}  ·  {rows:,} rows"):
            st.dataframe(info[["name", "type"]].rename(columns={"name": "column"}), hide_index=True, width="stretch")
    st.markdown("**Key relationships:** `results` links to `races`, `drivers`, `constructors` and `status`; "
                "`races` links to `circuits`; the standings tables link to `races` plus `drivers` or `constructors`.")
