"""The analysis behind the Findings page. Each function returns the data for one chart plus the numbers used in
its one-sentence finding. The same calculations are walked through step by step in notebooks/01_cleaning_and_eda.ipynb."""
import pandas as pd

from utils import cumulative, driver_stats, load

CLASSIFIED = ["Finished", "Lapped"]
NON_FINISH = ["Retired", "Disqualified"]


def _race():
    return load()[0].query("session == 'Race'")


def pole_vs_win():
    """Q1 - how much does qualifying decide the race?"""
    res, qual, _ = load()
    race = _race()
    wins = race[race.position == 1][["round", "driver", "grid"]]
    pole = qual[qual.position == 1][["round", "driver"]].rename(columns={"driver": "pole_driver"})
    merged = wins.merge(pole, on="round", how="left")
    seen = race[race.status.isin(CLASSIFIED) & (race.grid > 0)]
    return {
        "by_grid": wins.grid.value_counts().sort_index().rename_axis("grid").reset_index(name="wins"),
        "n": len(wins),
        "pole_wins": int((merged.driver == merged.pole_driver).sum()),
        "top3": int(wins.grid.between(1, 3).sum()),
        "worst": int(wins.grid.max()),
        "rho": round(seen.grid.rank().corr(seen.position.rank()), 2),  # Spearman = Pearson on ranks (no scipy needed)
    }


def sprint_effect():
    """Q2 - did the sprint races change the championship?"""
    official, race_only = driver_stats("All"), driver_stats("Race")
    top = official.head(3)
    table = pd.DataFrame({
        "driver": top.driver,
        "Race points only": [int(race_only.loc[race_only.driver == d, "points"].iloc[0]) for d in top.driver],
        "Race + sprint points": top.points.values,
    })
    return {
        "table": table,
        "champion": official.iloc[0].driver, "race_champion": race_only.iloc[0].driver,
        "margin_official": int(official.points.iloc[0] - official.points.iloc[1]),
        "margin_race": int(race_only.points.iloc[0] - race_only.points.iloc[1]),
        "runner_up": official.iloc[1].driver,
    }


def reliability_cost(top_n=4):
    """Q3 - how many points did retirements and disqualifications cost the title contenders?
    Estimate = number of non-finishes x the driver's average points in races he did finish."""
    race = _race()
    drivers = driver_stats().head(top_n).driver
    avg = race[race.status.isin(CLASSIFIED)].groupby("driver").points.mean()
    count = race[race.status.isin(NON_FINISH)].groupby("driver").size()
    rows = [{"driver": d, "non_finishes": int(count.get(d, 0)), "avg_points_when_finishing": round(avg[d], 1),
             "estimated_points_lost": round(count.get(d, 0) * avg[d])} for d in drivers]
    return {"table": pd.DataFrame(rows)}


def places_gained(min_races=8):
    """Q4 - who gains the most places between the starting grid and the flag?"""
    seen = _race()
    seen = seen[seen.status.isin(CLASSIFIED) & (seen.grid > 0)].copy()
    seen["gained"] = seen.grid - seen.position
    g = seen.groupby("driver").agg(races=("gained", "size"), avg_gained=("gained", "mean"))
    g = g[g.races >= min_races].sort_values("avg_gained", ascending=False).round(2).reset_index()
    return {"table": g}


def title_swing():
    """Q5 - how did the championship swing during the season?"""
    _, _, cal = load()
    cum = cumulative("All")
    champion = cum.iloc[:, -1].idxmax()
    leader = cum.idxmax()
    contenders = cum.iloc[:, -1].sort_values(ascending=False).index[:3]
    gap = {d: (cum.loc[d] - cum.loc[champion]) for d in contenders if d != champion}
    others = [d for d in leader.unique() if d != champion]
    rival = others[0] if others else None
    last_other = max((r for r, d in leader.items() if d != champion), default=0)
    names = cal.set_index("round").gp
    peak_round = int((cum.loc[rival] - cum.loc[champion]).idxmax()) if rival else None
    return {
        "gap": gap, "champion": champion, "rival": rival, "rounds_led": leader.value_counts().to_dict(),
        "takeover_round": last_other + 1, "takeover_gp": names.get(last_other + 1),
        "peak_lead": int((cum.loc[rival] - cum.loc[champion]).max()) if rival else 0,
        "peak_round": peak_round, "peak_gp": names.get(peak_round) if rival else None,
        "final_margin": int(cum.iloc[:, -1].sort_values(ascending=False).iloc[0] - cum.iloc[:, -1].sort_values(ascending=False).iloc[1]),
    }
