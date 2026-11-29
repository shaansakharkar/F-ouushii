"""The SQL used on the SQL Lab page and in notebooks/02_sql_history.ipynb (SQLite dialect)."""

QUERIES = [
    {
        "title": "Which constructors have won the most races?",
        "skills": "JOIN · GROUP BY · ORDER BY",
        "sql": """SELECT c.name AS constructor,
       COUNT(*)  AS wins
FROM results r
JOIN constructors c ON c.constructorId = r.constructorId
WHERE r.positionOrder = 1
GROUP BY c.name
ORDER BY wins DESC
LIMIT 10""",
        "chart": ("bar", "constructor", "wins"),
        "note": lambda d: f"{d.iloc[0, 0]} lead with {d.iloc[0, 1]} wins, ahead of {d.iloc[1, 0]} ({d.iloc[1, 1]}).",
    },
    {
        "title": "Has pole position become more valuable over the decades?",
        "skills": "JOIN · conditional aggregation · integer division",
        "sql": """SELECT (ra.year / 10) * 10 AS decade,
       COUNT(*)                   AS pole_starts,
       SUM(r.positionOrder = 1)   AS wins_from_pole,
       ROUND(100.0 * SUM(r.positionOrder = 1) / COUNT(*), 1) AS conversion_pct
FROM results r
JOIN races ra ON ra.raceId = r.raceId
WHERE r.grid = 1            -- starting from the front of the grid
GROUP BY decade
ORDER BY decade""",
        "chart": ("line", "decade", "conversion_pct"),
        "note": lambda d: (f"Converting the front row into a win rose from {d.conversion_pct.iloc[0]}% in the {d.decade.iloc[0]}s "
                           f"to {d.conversion_pct.iloc[-1]}% in the {d.decade.iloc[-1]}s."),
    },
    {
        "title": "How close was 2025 compared with every other championship?",
        "skills": "CTEs · multi-table JOIN · CASE · normalising across eras",
        "sql": """WITH last_race AS (            -- final round of each season
    SELECT year, MAX(round) AS last_round FROM races GROUP BY year
),
final AS (                     -- standings after that round
    SELECT ra.year, ds.points, ds.position
    FROM driver_standings ds
    JOIN races ra     ON ra.raceId = ds.raceId
    JOIN last_race lr ON lr.year = ra.year AND lr.last_round = ra.round
),
top2 AS (
    SELECT year,
           MAX(CASE WHEN position = 1 THEN points END) AS champion_pts,
           MAX(CASE WHEN position = 2 THEN points END) AS runner_up_pts
    FROM final GROUP BY year
)
SELECT year, champion_pts, runner_up_pts,
       ROUND(champion_pts - runner_up_pts, 1) AS margin,
       -- points systems differ by era, so compare the margin as a % of the champion's points
       ROUND(100.0 * (champion_pts - runner_up_pts) / champion_pts, 2) AS margin_pct
FROM top2
ORDER BY margin_pct ASC, year DESC
LIMIT 10""",
        "chart": ("bar", "year", "margin_pct"),
        "note": lambda d: (f"{int(d.year.iloc[0])} had the smallest margin ({d.margin.iloc[0]} points, {d.margin_pct.iloc[0]}% of the "
                           f"champion's total); next closest was {int(d.year.iloc[1])} at {d.margin_pct.iloc[1]}%."),
    },
    {
        "title": "How much has reliability improved?",
        "skills": "JOIN on a lookup table · CASE · LIKE",
        "sql": """SELECT (ra.year / 10) * 10 AS decade,
       COUNT(*) AS starts,
       ROUND(100.0 * SUM(CASE WHEN s.status = 'Finished' OR s.status LIKE '+%' THEN 0 ELSE 1 END)
             / COUNT(*), 1) AS non_finish_pct
FROM results r
JOIN races  ra ON ra.raceId  = r.raceId
JOIN status s  ON s.statusId = r.statusId
GROUP BY decade
ORDER BY decade""",
        "chart": ("line", "decade", "non_finish_pct"),
        "note": lambda d: (f"The share of starts that did not reach the flag fell from {d.non_finish_pct.max()}% at its peak "
                           f"to {d.non_finish_pct.iloc[-1]}% in the {d.decade.iloc[-1]}s."),
    },
    {
        "title": "Who is the most successful driver at each circuit?",
        "skills": "CTE · window function (ROW_NUMBER … PARTITION BY)",
        "sql": """WITH wins AS (
    SELECT ci.name AS circuit,
           d.forename || ' ' || d.surname AS driver,
           COUNT(*) AS wins
    FROM results r
    JOIN races    ra ON ra.raceId    = r.raceId
    JOIN circuits ci ON ci.circuitId = ra.circuitId
    JOIN drivers  d  ON d.driverId   = r.driverId
    WHERE r.positionOrder = 1
    GROUP BY ci.name, driver
),
ranked AS (
    SELECT circuit, driver, wins,
           ROW_NUMBER() OVER (PARTITION BY circuit ORDER BY wins DESC) AS rn
    FROM wins
)
SELECT circuit, driver, wins
FROM ranked
WHERE rn = 1
ORDER BY wins DESC
LIMIT 10""",
        "chart": None,
        "note": lambda d: f"{d.driver.iloc[0]} holds the record at {d.circuit.iloc[0]} with {d.wins.iloc[0]} wins.",
    },
    {
        "title": "Dominance: how much of a season's constructor points did the champion take?",
        "skills": "CTEs · aggregation · self-referencing JOIN",
        "sql": """WITH last_race AS (
    SELECT year, MAX(round) AS last_round FROM races GROUP BY year
),
final AS (
    SELECT ra.year, cs.constructorId, cs.points, cs.position
    FROM constructor_standings cs
    JOIN races ra     ON ra.raceId = cs.raceId
    JOIN last_race lr ON lr.year = ra.year AND lr.last_round = ra.round
),
share AS (
    SELECT year,
           MAX(CASE WHEN position = 1 THEN points END) AS champion_pts,
           SUM(points) AS total_pts
    FROM final GROUP BY year
)
SELECT s.year, c.name AS champion_constructor, s.champion_pts,
       ROUND(100.0 * s.champion_pts / s.total_pts, 1) AS share_pct
FROM share s
JOIN final f ON f.year = s.year AND f.position = 1
JOIN constructors c ON c.constructorId = f.constructorId
ORDER BY share_pct DESC
LIMIT 10""",
        "chart": ("bar", "year", "share_pct"),
        "note": lambda d: f"The most dominant season on record is {int(d.year.iloc[0])}: {d.champion_constructor.iloc[0]} took {d.share_pct.iloc[0]}% of all constructor points.",
    },
    {
        "title": "2025: who won each race and from where did they start?",
        "skills": "JOIN · filtering · cross-checking against the pandas analysis",
        "sql": """SELECT ra.round,
       ra.name AS grand_prix,
       d.forename || ' ' || d.surname AS winner,
       r.grid AS winner_grid_slot
FROM results r
JOIN races   ra ON ra.raceId  = r.raceId
JOIN drivers d  ON d.driverId = r.driverId
WHERE ra.year = 2025 AND r.positionOrder = 1
ORDER BY ra.round""",
        "chart": None,
        "note": lambda d: f"{int((d.winner_grid_slot <= 3).sum())} of {len(d)} winners started in the top three according to this database.",
        "cross": lambda: (f" The 2025 results file used on the Findings page gives {__import__('analysis').pole_vs_win()['top3']}, so the two "
                          "sources record at least one start slightly differently (for example after a grid penalty or a pit-lane start) — "
                          "exactly the kind of discrepancy an analyst should investigate before trusting a number."),
    },
]
