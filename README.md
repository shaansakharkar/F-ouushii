# Season ’25 — Why was the F1 championship decided by 2 points?

A data analysis project on the 2025 Formula 1 season: cleaned and validated race, sprint and qualifying data,
five analytical findings, SQL analysis of 76 seasons of history, and an interactive **Streamlit** app.

**Live app:** _add your Streamlit link here_ · **Notebooks:** [`01_cleaning_and_eda`](notebooks/01_cleaning_and_eda.ipynb) · [`02_sql_history`](notebooks/02_sql_history.ipynb)

## The question
Lando Norris won the 2025 title by **2 points** over Max Verstappen (423 vs 421), with Oscar Piastri another 11 back.
When a championship is that close, every detail matters. I used the data to ask:
*what decided it, and how unusual was it?*

## Key findings
| # | Question | Finding |
|---|---|---|
| 1 | How much does qualifying decide the race? | The pole-sitter won **16 of 24** races and **23 of 24** winners started in the top three, yet start vs finish correlates at only 0.77 (Spearman). |
| 2 | Did the sprint races change the championship? | No: Norris led on race points alone (394 vs 389), but sprint points **cut his margin from 5 to 2 points**. |
| 3 | What did reliability cost the contenders? | Non-finishes cost an estimated **56 points (Norris), 35 (Piastri) and 17 (Verstappen)** — each far more than the 2-point margin. |
| 4 | Who gains the most places on race day? | Hülkenberg gained **+6.7** places per race on average; Hadjar lost 1.1. |
| 5 | How did the title race swing? | Piastri led for **15 of 24 rounds** and by up to **34 points** after the Dutch GP; Norris took the lead for good after Mexico City. |
| 6 | How unusual was 2025? (SQL, 1950–2025) | The **closest championship finish on record**: a margin of 0.47 % of the champion's points (next closest: 1984, 0.69 %). |

![Qualifying](docs/finding_1_qualifying.png)
![Sprints](docs/finding_2_sprints.png)
![Reliability](docs/finding_3_reliability.png)
![Places gained](docs/finding_4_places_gained.png)
![Title race](docs/finding_5_title_swing.png)

<!-- Add screenshots of the live app here, e.g.:
![Findings page](docs/screenshot_findings.png)
![SQL Lab](docs/screenshot_sql_lab.png)
-->

## How the app is organised
Start on **Start here**, then follow the numbered menu.

| Menu | What it is |
|---|---|
| **Start here** | The question, the answer in 30 seconds (4 headline numbers) and a guide to the rest |
| **1 · Findings** | Five questions, each with a chart, a one-sentence answer and a method note |
| **2 · Explore** | Standings, any driver, any team, any race (circuit map, podium, results), a two-driver comparison and extra charts |
| **3 · SQL Lab** | 7 guided queries and a read-only SQL box over 1950–2025 history (joins, CTEs, window functions) |
| **4 · Data & Methods** | Sources, cleaning pipeline, **live validation checks**, data dictionary, limitations |

## Data and method
* **2025 data** (599 race + sprint rows, 479 qualifying rows, 24 rounds, 21 drivers) from the open dataset by **toUpperCase78**, compiled from formula1.com.
* **History** (27,238 race results, 1,149 races, 1950–2025) from an Ergast-style database export, used for SQL.
* **Cleaning:** unified race and sprint results; standardised team names; converted mixed position values (`NC`, `DQ`) to numbers; derived a `status` field; fixed calendar errors (date year typo, spelling).
* **Validation (7 automated checks):** no duplicate rows; every race awards exactly 101 points and every sprint 36; positions unique per race; no missing key values; **season totals match the official classification** (423 / 421 / 410); 24 rounds in date order.
* Full detail, with code, in the [EDA notebook](notebooks/01_cleaning_and_eda.ipynb).

## SQL highlights
Joins, CTEs, `CASE` aggregation and a window function (`ROW_NUMBER() OVER (PARTITION BY …)`) — see [`02_sql_history`](notebooks/02_sql_history.ipynb).
Pole-to-win conversion rose from 37.6 % (1950s) to 55.4 % (2020s); the share of starts not reaching the flag fell from 61.5 % to 14.1 %.

## Tech stack
Python · pandas · Plotly · Streamlit · SQLite · Jupyter · matplotlib

## Run locally
```
pip install -r requirements.txt
streamlit run app.py
```
Notebooks: `pip install jupyter matplotlib`, then open the files in `notebooks/` (run from that folder).

## Project structure
```
app.py                  entry point and numbered menu          theme.py   the look
start.py                Start here                             utils.py   data loading, helpers, charts
findings.py             the five findings                      analysis.py the calculations behind them
explore.py              runs standings.py, drivers.py, teams.py, races.py, compare.py, insights.py
sql_lab.py              SQL Lab page      sqldb.py (database)  sql_queries.py (the SQL)
methods.py              Data & Methods page
bundle.py, history_bundle.py   embedded data and images (the app needs no data folder)
notebooks/              01 cleaning + EDA, 02 SQL history
data/raw, data/history  original and history tables            docs/   charts used in this README
```

## Limitations and next steps
One season (24 races) describes but cannot predict; there is no lap-level data; points lost to reliability is a simple estimate
(non-finishes × average points when finishing); grid penalties make the starting slot differ from the qualifying position.
Next: add lap times and pit stops, model finishing position from grid and team, compare team-mates.

## Credits
2025 data and images: **toUpperCase78** — formula1-datasets (GPL-3.0; keep this credit and check the licence if you redistribute the data).
Independent fan project, not affiliated with Formula 1.
