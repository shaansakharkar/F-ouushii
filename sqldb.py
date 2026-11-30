"""Read-only SQLite database of 1950-2025 Formula 1 history (shared by SQL Lab and the Start page)."""
import base64
import io
import re
import sqlite3
import time
import zlib

import pandas as pd
import streamlit as st

from utils import ROOT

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
