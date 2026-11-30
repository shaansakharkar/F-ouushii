import plotly.express as px
import streamlit as st

from sql_queries import QUERIES
from sqldb import TABLES, database, run_sql
from utils import finding, heading, show, style, text

con = database()
if con is None:
    st.error("The historical tables are missing. Upload history_bundle.py (or the data/history folder) next to app.py.")
    st.stop()

n_seasons = run_sql("SELECT COUNT(*) AS n FROM seasons").n[0]
n_results = run_sql("SELECT COUNT(*) AS n FROM results").n[0]
heading("SQL Lab", f"The same racing data in a database: {n_seasons} seasons and {n_results:,} race results, queried with SQL.")
text("<b>How to use this page:</b> 1) pick a question in <i>Guided queries</i>; 2) read the SQL; 3) see the result and the one-sentence finding. "
     "Or open <i>Write your own</i> to run a query yourself.")

tab_guided, tab_own, tab_schema = st.tabs(["Guided queries", "Write your own", "Tables"])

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
