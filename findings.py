"""Findings: five questions answered from the data, each with a chart and a one-sentence takeaway."""
import plotly.graph_objects as go
import streamlit as st

from analysis import places_gained, pole_vs_win, reliability_cost, sprint_effect, title_swing
from utils import driver_colors, finding, heading, load, short, show, style, text

res, qual, cal = load()
colors = driver_colors()
rounds = len(cal)

p1, p2, p3, p4, p5 = pole_vs_win(), sprint_effect(), reliability_cost(), places_gained(), title_swing()
best, worst = p4["table"].iloc[0], p4["table"].iloc[-1]
lost = p3["table"].sort_values("estimated_points_lost", ascending=False).head(3)


def section(n, question):
    st.markdown(f'<div class="k" style="margin-top:44px">Question {n}</div>'
                f'<div style="font:700 26px/1.2 \'Titillium Web\';margin:2px 0 12px">{question}</div>', unsafe_allow_html=True)


heading("Findings", f"{rounds} races · 5 questions")
text("<b>Goal:</b> go beyond the standings and use the race, sprint and qualifying data to explain <i>why</i> the 2025 "
     "championship finished so close. Every number below is calculated live from the cleaned data (see <b>Data &amp; Methods</b>).")

st.markdown("#### The answers at a glance")
st.markdown(
    f"1. **Qualifying matters a lot, but isn't everything:** pole won {p1['pole_wins']} of {p1['n']} races.\n"
    f"2. **Sprints narrowed the title race:** {short(p2['champion'])}'s margin shrank from {p2['margin_race']} to {p2['margin_official']} points.\n"
    f"3. **Reliability was costly:** non-finishes cost {short(lost.iloc[0].driver)} an estimated {int(lost.iloc[0].estimated_points_lost)} points.\n"
    f"4. **Race pace shows up in places gained:** {short(best.driver)} gained {best.avg_gained:+.1f} places per race on average.\n"
    f"5. **The lead swung late:** {short(p5['rival'])} led for {p5['rounds_led'].get(p5['rival'], 0)} of {rounds} rounds.")

# ---------------------------------------------------------------- 1
section(1, "How much does qualifying decide the race?")
g = p1["by_grid"]
fig = go.Figure(go.Bar(x=[f"P{x}" for x in g.grid], y=g.wins, text=g.wins, textposition="outside", cliponaxis=False,
                       marker_color=["#e10600" if x == 1 else "#949498" for x in g.grid]))
fig.update_layout(xaxis_title="Winner's starting position", yaxis_title="Races won", showlegend=False)
show(style(fig, 360))
finding(f"The pole-sitter won {p1['pole_wins']} of {p1['n']} races and {p1['top3']} of {p1['n']} winners started in the top three, "
        f"but starting position is not destiny (Spearman correlation between start and finish: {p1['rho']}).")
with st.expander("How this was calculated"):
    st.markdown("Winners' starting grid slots come from the race results; the pole-sitter comes from the qualifying table. "
                "The Spearman correlation is computed on every classified race finish where the driver started from a grid slot "
                "(pit-lane starts excluded).")

# ---------------------------------------------------------------- 2
section(2, "Did the sprint races change the championship?")
t = p2["table"]
fig = go.Figure()
for col, color in (("Race points only", "#949498"), ("Race + sprint points", "#e10600")):
    fig.add_bar(name=col, x=[short(d) for d in t.driver], y=t[col], text=t[col], textposition="outside", marker_color=color, cliponaxis=False)
fig.update_layout(barmode="group", yaxis_title="Points")
show(style(fig, 380))
a, b = st.columns(2)
a.metric("Margin over runner-up, race points only", f"{p2['margin_race']} pts")
b.metric("Margin with sprint points (official)", f"{p2['margin_official']} pts", f"{p2['margin_official'] - p2['margin_race']:+d}")
if p2["champion"] == p2["race_champion"]:
    finding(f"{short(p2['champion'])} would have been champion on race points alone, so the sprints did not decide the title — "
            f"they cut his margin over {short(p2['runner_up'])} from {p2['margin_race']} to {p2['margin_official']} points.")
else:
    finding(f"The sprints changed the champion: {short(p2['race_champion'])} led on race points alone, but {short(p2['champion'])} "
            f"won the official title by {p2['margin_official']} points.")
with st.expander("How this was calculated"):
    st.markdown("Race points and sprint points are summed per driver, once with and once without the six sprint results. "
                "Official standings use both.")

# ---------------------------------------------------------------- 3
section(3, "How many points did reliability problems cost the title contenders?")
t = p3["table"]
fig = go.Figure(go.Bar(x=[short(d) for d in t.driver], y=t.estimated_points_lost, marker_color=[colors[d] for d in t.driver],
                       text=[f"{n} non-finish{'es' if n != 1 else ''}" for n in t.non_finishes], textposition="outside", cliponaxis=False))
fig.update_layout(yaxis_title="Estimated points lost", showlegend=False)
show(style(fig, 360))
bits = ", ".join(f"{short(r.driver)}'s {r.non_finishes} cost about {int(r.estimated_points_lost)}" for r in lost.itertuples())
finding(f"Retirements and disqualifications were expensive: {bits} points — each far more than the {p2['margin_official']}-point margin "
        f"that decided the title.")
with st.expander("How this was calculated (and its limits)"):
    st.markdown("Estimated points lost = the number of races a driver retired from or was disqualified from × his average points in "
                "races he finished. It is a simple estimate, not a simulation: it ignores who he would have raced against.")
    st.dataframe(t.rename(columns={"driver": "Driver", "non_finishes": "Non-finishes",
                                   "avg_points_when_finishing": "Avg pts when finishing",
                                   "estimated_points_lost": "Estimated points lost"}), hide_index=True, width="stretch")

# ---------------------------------------------------------------- 4
section(4, "Which drivers gain the most places on race day?")
tab = p4["table"]
show_tab = tab.head(6).iloc[::-1] if len(tab) < 14 else tab.iloc[list(range(6)) + list(range(len(tab) - 6, len(tab)))].iloc[::-1]
fig = go.Figure(go.Bar(x=show_tab.avg_gained, y=[short(d) for d in show_tab.driver], orientation="h",
                       marker_color=["#27F4D2" if v >= 0 else "#e10600" for v in show_tab.avg_gained],
                       text=[f"{v:+.1f}" for v in show_tab.avg_gained], textposition="outside", cliponaxis=False))
fig.update_layout(xaxis_title="Average places gained per race (grid position − finishing position)", showlegend=False)
show(style(fig, 460))
finding(f"{short(best.driver)} gained {best.avg_gained:+.1f} places per race and {short(worst.driver)} lost {abs(worst.avg_gained):.1f}, "
        f"a reminder that where you start limits how much you can gain.")
with st.expander("How this was calculated"):
    st.markdown("Only classified finishes from a normal grid slot are counted, and drivers need at least 8 such races. "
                "Places gained = starting grid position − finishing position. The chart shows the six best and six worst.")

# ---------------------------------------------------------------- 5
section(5, "How did the title race swing during the season?")
fig = go.Figure()
for d, gap in p5["gap"].items():
    fig.add_trace(go.Scatter(x=list(gap.index), y=gap.values, name=f"{short(d)} vs {short(p5['champion'])}", mode="lines+markers",
                             line=dict(width=3, color=colors[d])))
fig.add_hline(y=0, line_color="#ffffff", line_dash="dot", annotation_text=f"{short(p5['champion'])} (champion)", annotation_position="bottom right")
fig.add_vline(x=p5["takeover_round"] - .5, line_color="#e10600", line_dash="dash")
fig.update_layout(xaxis_title="Round", yaxis_title="Points relative to the champion", hovermode="x unified")
show(style(fig, 420))
finding(f"{short(p5['rival'])} led the championship for {p5['rounds_led'].get(p5['rival'], 0)} of {rounds} rounds and was up to "
        f"{p5['peak_lead']} points ahead after the {p5['peak_gp']}, but {short(p5['champion'])} took the lead for good after the "
        f"{p5['takeover_gp']} and won by {p5['final_margin']} points.")
with st.expander("How this was calculated"):
    st.markdown("Cumulative official points (race + sprint) per driver after each round, shown relative to the eventual champion. "
                "The dashed red line marks the round after which the champion was never again behind in the standings.")

st.caption("All findings come from one season (24 races), so treat them as descriptive, not predictive. "
           "See the SQL Lab page for how 2025 compares with the full 1950–2025 history.")
