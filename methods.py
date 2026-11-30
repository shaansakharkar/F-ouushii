"""Data & Methods: sources, cleaning pipeline, live validation checks, data dictionary and limitations."""
import pandas as pd
import streamlit as st

from utils import driver_stats, heading, load, text

res, qual, cal = load()
heading("Data & Methods", "How the data was prepared, how it was checked, and what it cannot tell you.")
text("Good analysis starts with trustworthy data. This page documents where the data comes from, every cleaning step, "
     "the checks that prove the totals are right, and what the data cannot tell you.")

t_src, t_clean, t_valid, t_dict, t_limit = st.tabs(["Sources", "Cleaning pipeline", "Validation", "Data dictionary", "Limitations"])

with t_src:
    st.dataframe(pd.DataFrame([
        ["2025 race results, sprint results, qualifying results and calendar", "Formula 1 2025 season datasets by toUpperCase78 (GitHub: toUpperCase78/formula1-datasets), compiled from formula1.com", "Main analysis, dashboard pages, Findings"],
        ["Historical tables, 1950–2025 (races, results, drivers, constructors, circuits, status, qualifying, standings)", "Ergast-style Formula 1 database export (CSV)", "SQL Lab"],
        ["Driver, car and circuit images", "Same dataset repository", "Presentation only"],
    ], columns=["Data", "Source", "Used for"]), hide_index=True, width="stretch")
    st.markdown("**Credit:** the 2025 data and images come from the open dataset by **toUpperCase78**, who asks that work built on it "
                "credits the original repository. That repository is licensed GPL-3.0, so keep the credit and check the licence terms "
                "if you redistribute the data. This is an independent fan project, not affiliated with Formula 1.")

with t_clean:
    st.markdown("""
1. **Combined race and sprint results** into one long table with a `session` column, so points can be summed or split by session.
2. **Standardised team names** — e.g. `McLaren Mercedes` → `McLaren`, `Red Bull Racing Honda RBPT` → `Red Bull Racing` — so teams group correctly even when drivers change teams mid-season.
3. **Made positions numeric** — the source mixes numbers with `NC` and `DQ`; non-classified rows get a blank position.
4. **Derived a `status` column** from the mixed `Time/Retired` field: a time or `+x.xxx` gap → *Finished*; `+1 lap` → *Lapped*; `DNF` → *Retired*; `DSQ` → *Disqualified*; `DNS` → *Did not start*.
5. **Fixed errors in the calendar** — Austrian GP date year (2029 → 2025), circuit name (`Aurodromo` → `Autódromo`), lap-record holder (`Schumacter` → `Schumacher`).
6. **Matched rounds to results** by order of first appearance, then confirmed against the calendar.
7. **Added derived fields**: sprint-weekend flag, cumulative points per round, places gained (grid − finish).
8. **Validated** the result against known totals (next tab).
""")
    st.dataframe(pd.DataFrame({
        "Source value": ["McLaren Mercedes", "NC", "DNF", "+1 lap", "29/06/2029", "Aurodromo José Carlos Pace"],
        "Cleaned value": ["McLaren", "(blank position)", "Retired", "Lapped", "29/06/2025", "Autódromo José Carlos Pace"],
        "Field": ["team", "position", "status", "status", "calendar date", "calendar circuit"],
    }), hide_index=True, width="stretch")

with t_valid:
    race, sprint = res[res.session == "Race"], res[res.session == "Sprint"]
    official = driver_stats().head(3)
    races_unique = race.dropna(subset=["position"]).groupby("round").position.apply(lambda s: s.is_unique).all()
    checks = [
        ("No duplicate driver rows within a session", "0 duplicates", f"{res.duplicated(['round', 'session', 'driver']).sum()} duplicates",
         res.duplicated(["round", "session", "driver"]).sum() == 0),
        ("Every race awards 101 points (25+18+15+12+10+8+6+4+2+1)", "101 in all rounds", f"{sorted(race.groupby('round').points.sum().unique())}",
         set(race.groupby("round").points.sum()) == {101}),
        ("Every sprint awards 36 points (8+7+6+5+4+3+2+1)", "36 in all sprints", f"{sorted(sprint.groupby('round').points.sum().unique())}",
         set(sprint.groupby("round").points.sum()) == {36}),
        ("Classified positions are unique within each race", "unique", "unique" if races_unique else "duplicates found", bool(races_unique)),
        ("No missing values in round, driver, team, points", "0 missing", f"{int(res[['round', 'driver', 'team', 'points']].isna().sum().sum())} missing",
         res[["round", "driver", "team", "points"]].isna().sum().sum() == 0),
        ("Season totals match the official final classification", "Norris 423 · Verstappen 421 · Piastri 410",
         " · ".join(f"{r.driver.split()[-1]} {r.points}" for r in official.itertuples()),
         dict(zip(official.driver, official.points)) == {"Lando Norris": 423, "Max Verstappen": 421, "Oscar Piastri": 410}),
        ("24 rounds with increasing dates", "24, increasing", f"{len(cal)}, {'increasing' if cal.date.is_monotonic_increasing else 'not sorted'}",
         len(cal) == 24 and cal.date.is_monotonic_increasing),
    ]
    out = pd.DataFrame(checks, columns=["Check", "Expected", "Found", "ok"])
    out["Result"] = out.ok.map({True: "✅ Pass", False: "❌ Fail"})
    st.dataframe(out.drop(columns="ok"), hide_index=True, width="stretch")
    st.caption(f"{int(out.ok.sum())} of {len(out)} checks pass. These run live every time the page loads.")

with t_dict:
    def table(rows):
        return pd.DataFrame(rows, columns=["Column", "Type", "Description"])

    st.markdown("**results** — one row per driver per session (race or sprint)")
    st.dataframe(table([
        ["round", "int", "Round number, 1–24"], ["track", "text", "Country or venue name from the source"],
        ["session", "text", "Race or Sprint"], ["position", "float", "Finishing position; blank if not classified"],
        ["driver", "text", "Driver name"], ["team", "text", "Standardised team name"], ["no", "int", "Car number"],
        ["grid", "int", "Starting grid slot; 0 = pit-lane start"], ["laps", "int", "Laps completed"],
        ["time", "text", "Winner's time, gap to winner, or retirement reason"],
        ["status", "text", "Finished, Lapped, Retired, Disqualified, Did not start (derived)"],
        ["points", "int", "Points awarded in that session"], ["fastest_lap", "text", "Yes if the driver set the fastest lap (races only)"],
        ["fastest_lap_time", "text", "Time of the fastest lap (races only)"]]), hide_index=True, width="stretch")
    st.markdown("**qualifying** — one row per driver per round")
    st.dataframe(table([
        ["round, track", "int, text", "As above"], ["position", "float", "Qualifying position"], ["driver, team, no", "text, text, int", "As above"],
        ["q1, q2, q3", "text", "Best lap time in each session; blank if the driver was eliminated or set no time"]]), hide_index=True, width="stretch")
    st.markdown("**calendar** — one row per round")
    st.dataframe(table([
        ["round, track, gp", "int, text, text", "Round number, source venue name, Grand Prix name"], ["date", "date", "Race date"],
        ["country, city, circuit", "text", "Location"], ["laps, length_km, race_km", "number", "Race length facts"],
        ["lap_record, record_owner, record_year", "text/int", "Official lap record"], ["turns, drs_zones, first_gp", "int", "Circuit facts"],
        ["has_sprint", "bool", "True for the six sprint weekends (derived)"]]), hide_index=True, width="stretch")

with t_limit:
    st.markdown("""
- **One season of detail.** The 2025 data has no lap times, pit stops, tyre or weather data, so questions about *how* a race was won can't be answered. The SQL Lab history is race-level only.
- **Small sample.** 24 races is enough to describe 2025 but not to predict future seasons; correlations here are not causes.
- **Mid-season driver changes** (Colapinto for Doohan, Lawson and Tsunoda switching seats) mean 21 drivers appear, and team totals include more than two drivers.
- **Final-classification points.** Points reflect the dataset's final classification when it was built; later penalty changes would not appear.
- **Grid slot vs. pole.** Grid penalties mean the starting slot can differ from the qualifying position. Finding 1 uses qualifying for "pole" and the grid for "top three", and the SQL history uses the grid slot as a proxy for pole.
- **Finding 3 is an estimate.** Points lost to reliability are modelled as non-finishes × average points when finishing — a simple approximation, not a simulation.
- **Era comparisons.** Points systems changed many times since 1950, so the SQL Lab compares margins as a percentage of the champion's points rather than raw points.
""")
