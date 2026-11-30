# Resume bullets — Season ’25 F1 data analysis project

## Three bullets (pick 2–3)
* **Cleaned and validated** 599 race/sprint and 479 qualifying records across 24 Grands Prix with pandas (standardised team names, derived finishing status, fixed date and spelling errors), and **reconciled season totals to the official championship classification** (423 / 421 / 410) using 7 automated data-quality checks.
* **Analysed what decided the closest title race on record** (2-point margin): found pole converted in 16 of 24 races, sprint points **cut the leader's margin from 5 to 2 points**, and reliability losses cost each of the top three an estimated **17–56 points**, more than the margin.
* **Wrote 7 SQL queries** (joins, CTEs, window functions) over 76 seasons and 27,000+ race results to show 2025 was the **tightest championship finish since 1950** (0.47 % of the champion's points) and to quantify long-run trends (pole-to-win 37.6 % → 55.4 %; non-finish rate 61.5 % → 14.1 %).

## Fourth bullet (if the role is about dashboards)
* **Built and deployed a guided interactive Streamlit app** (pandas, Plotly) with a Start page, a Findings page, an Explore section (standings, drivers, teams, races, driver comparison), an in-browser SQL lab and a Data & Methods page with live validation checks, backed by two reproducible Jupyter notebooks.

## One-line version
Formula 1 2025 analysis: pandas cleaning + validation, SQL on 76 seasons, 5 findings, deployed Streamlit app (Python, SQL, Plotly).

## LinkedIn / portfolio blurb
The 2025 F1 championship was decided by 2 points. I cleaned and validated the race, sprint and qualifying data, answered five questions about what decided it, put it in historical context with SQL (it was the closest finish since 1950), and published everything as an interactive Streamlit app with documented methods and limitations.

## Be ready to explain in an interview
1. **The problem:** why a 2-point margin makes the details matter.
2. **The data work:** what was wrong with the raw data and how you proved the cleaned totals were right (101 points per race, 36 per sprint, official totals).
3. **One finding in depth:** e.g. why sprints *narrowed* the margin (5 → 2) rather than decided it, and the limits of your reliability estimate.
4. **A SQL query line by line:** the CTE and window-function queries.
5. **A mistake you caught:** two sources disagreed on one winner's starting slot (23 vs 22 in the top three) — you investigated rather than trusting one.
6. **Limits:** one season, no lap data, estimate not simulation.

If AI tools helped you build it, say so plainly, and make sure you can explain every chart, query and number yourself — that is what interviewers test.
