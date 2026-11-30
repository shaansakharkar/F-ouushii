"""Start here: the question, the answer in 30 seconds, and a numbered guide to the rest of the app."""
import streamlit as st

from analysis import pole_vs_win, reliability_cost, sprint_effect
from sql_queries import QUERIES
from sqldb import run_sql
from utils import page_path, subheading, text

st.markdown('<h1 class="hero">Why was the 2025 F1 championship decided by <b>2 points</b>?</h1>', unsafe_allow_html=True)
st.markdown('<p class="ps">A data analysis project on the Formula 1 2025 season: cleaned and checked data, five findings, '
            'SQL on 76 seasons of history, and tools to explore every driver, team and race.</p>', unsafe_allow_html=True)

sprint, pole, rel = sprint_effect(), pole_vs_win(), reliability_cost()
close = run_sql(QUERIES[2]["sql"]).iloc[0]
worst = rel["table"].sort_values("estimated_points_lost", ascending=False).iloc[0]

subheading("The answer in 30 seconds")
a, b, c, d = st.columns(4)
a.metric("Title margin", f"{sprint['margin_official']} points", f"{sprint['champion'].split()[-1]} over {sprint['runner_up'].split()[-1]}", delta_color="off")
b.metric("Closest finish on record", f"{close.margin_pct}%", f"of the champion's points ({int(close.year)}, 1950–2025)", delta_color="off")
c.metric("Pole-sitters who won", f"{pole['pole_wins']} of {pole['n']}", "qualifying matters, but isn't everything", delta_color="off")
d.metric("Points lost to reliability", f"~{int(worst.estimated_points_lost)}", f"{worst.driver.split()[-1]}, estimated", delta_color="off")
text("With a margin this small, every detail counted: the sprint races, each retirement and each qualifying session. "
     "The pages below show how.")

subheading("How to use this app", "Follow the numbers, or jump to what interests you.")
steps = [
    ("1", "Findings", "findings", "Five questions, each with a chart and a one-sentence answer. Start here if you have two minutes."),
    ("2", "Explore", "explore", "Look up any driver, team or race, and compare two drivers side by side."),
    ("3", "SQL Lab", "sql_lab", "See how 2025 compares with 76 seasons of history, and run your own SQL."),
    ("4", "Data & Methods", "methods", "Where the data comes from, how it was cleaned, and proof the numbers are right."),
]
for col, (n, title, page, blurb) in zip(st.columns(4), steps):
    with col.container(border=True):
        st.markdown(f"#### {n} · {title}")
        st.write(blurb)
        st.page_link(page_path(page), label=f"Open {title} →")

st.caption("Data: Formula 1 2025 season datasets by toUpperCase78 (compiled from formula1.com) and an Ergast-style historical "
           "database. Independent fan project, not affiliated with Formula 1.")
