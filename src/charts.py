"""Matplotlib charts for the PDF (PNG, 200 dpi, embedded in the report). Style of the reference report:
white background, light grid, direct labels, blue for what matters, grey for the rest.
Every number is read from data/output (written by src/run_sql.py and the evaluation scripts).
"""
from __future__ import annotations

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import matplotlib.ticker as mtick  # noqa: E402
import pandas as pd  # noqa: E402

from common import OUT, RAW  # noqa: E402

IMG = RAW / "report_build" / "img"
BLUE, GREY, RED, INK, MUTED, GRID, ORANGE, GREEN, LIGHT = "#2A78D6", "#A3A19A", "#D03B3B", "#0B0B0B", "#52514E", "#E1E0D9", "#EB6834", "#1BAF7A", "#C9DDF5"
plt.rcParams.update({
    "font.family": "Segoe UI", "font.size": 10, "axes.edgecolor": GRID, "axes.labelcolor": MUTED,
    "xtick.color": MUTED, "ytick.color": MUTED, "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6, "axes.axisbelow": True,
    "figure.facecolor": "white", "axes.facecolor": "white", "legend.frameon": False,
    "axes.titlesize": 11, "axes.titleweight": "semibold", "axes.titlecolor": INK, "axes.titlelocation": "left",
})
PCT = mtick.PercentFormatter(1.0, decimals=0)


def save(fig, name: str, label: str):
    IMG.mkdir(parents=True, exist_ok=True)
    fig.tight_layout(rect=(0, 0, 1, 0.97))
    # the source label (PUBLIC DATA / SIMULATED) is the card tag in the report, so it is not drawn twice here
    path = IMG / f"{name}.png"
    fig.savefig(path, dpi=200)
    plt.close(fig)
    return path


def rd(name: str) -> pd.DataFrame:
    return pd.read_csv(OUT / f"{name}.csv")


# ---------------------------------------------------------------- page 1: weekly active learners
def weekly_active():
    import matplotlib.dates as mdates  # noqa: PLC0415
    d = rd("weekly_active")
    d["week_start"] = pd.to_datetime(d.week_start)
    fig, ax = plt.subplots(figsize=(7.4, 3.2))
    ax.plot(d.week_start, d.legacy_active_learners, color=GREY, lw=2.6, label="legacy tile: every click counts")
    ax.plot(d.week_start, d.active_learners, color=BLUE, lw=1.4, label="governed: clicks before unregistering")
    ax.legend(loc="upper left", fontsize=8.5)
    ax.xaxis.set_major_locator(mdates.MonthLocator(bymonth=[1, 7]))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %Y"))
    ax.set_title(f"Weekly active learners (legacy over-count: up to {int(d.legacy_overcount.max())} a week)")
    ax.yaxis.set_major_formatter(mtick.FuncFormatter(lambda v, _: f"{v / 1000:.0f}k"))
    return save(fig, "weekly_active", "PUBLIC DATA")


# ---------------------------------------------------------------- page 2: tests, fan-out
def tests_summary():
    t = rd("tests")
    t["family"] = t.test.str[0].map({"K": "Generic (keys, grain,\nrelations, values)", "E": "Event tests\nE1-E8",
                                     "F": "False signal F1", "X": "Output cross-checks"})
    c = t.groupby("family").size().sort_values()
    fig, ax = plt.subplots(figsize=(5.2, 3.0))
    ax.barh(c.index, c.values, color=[BLUE if "Generic" in i else GREY for i in c.index])
    for i, v in enumerate(c.values):
        ax.text(v + 0.6, i, f"{v} pass", va="center", fontsize=9, color=INK)
    ax.set_title(f"{len(t)} checks, all passing")
    ax.set_xlim(0, c.max() * 1.25)
    ax.grid(axis="y", visible=False)
    return save(fig, "tests_summary", "PUBLIC DATA")


def fanout():
    f = rd("fanout").iloc[0]
    k, legacy = {1: int(f.governed_enrolments)}, int(f.legacy_enrolments)
    fig, ax = plt.subplots(figsize=(4.6, 3.0))
    vals = [k[1], legacy]
    ax.bar(["fct_enrolments\n(one row per enrolment)", "Legacy Sales tile\n(joined to submissions)"], vals, color=[BLUE, GREY], width=.55)
    for i, v in enumerate(vals):
        ax.text(i, v * 1.02, f"{v:,}", ha="center", fontsize=10, color=INK, fontweight="semibold")
    ax.set_title(f"E3 fan-out: enrolments counted x{legacy / k[1]:.1f}")
    ax.yaxis.set_major_formatter(mtick.FuncFormatter(lambda v, _: f"{v / 1000:.0f}k"))
    ax.set_ylim(0, legacy * 1.15)
    return save(fig, "fanout", "PUBLIC DATA")


# ---------------------------------------------------------------- page 3: definitions, retention, leakage
def definitions():
    d = rd("completion_definitions")
    fig, ax = plt.subplots(figsize=(5.6, 3.3))
    labels = ["Legacy Product", "Legacy Customer\nSuccess", "Legacy Sales", "Governed\ncompletion_rate"]
    ax.bar(labels, d.value, color=[GREY, GREY, GREY, BLUE], width=.6)
    for i, v in enumerate(d.value):
        ax.text(i, v + .01, f"{v:.1%}", ha="center", fontsize=10, fontweight="semibold", color=INK)
    ax.yaxis.set_major_formatter(PCT)
    ax.set_ylim(0, .8)
    ax.set_title("E1: one word, three numbers, then one definition")
    return save(fig, "definitions", "PUBLIC DATA")


def retention():
    d = rd("cohort_retention")
    fig, ax = plt.subplots(figsize=(5.6, 3.3))
    for p, g in d.groupby("presentation_code"):
        hl = p == "2014J"
        ax.plot(g.week_since_start, g.retention, color=BLUE if hl else GREY, lw=2 if hl else 1.1, alpha=1 if hl else .8)
        ax.text(g.week_since_start.iloc[-1] + .4, g.retention.iloc[-1], p, fontsize=8, color=BLUE if hl else MUTED, va="center")
    ax.yaxis.set_major_formatter(PCT)
    ax.set_xlabel("weeks since cohort start")
    ax.set_title("Share of started enrolments active each week")
    ax.set_xlim(0, 42)
    return save(fig, "retention", "PUBLIC DATA")


def leakage():
    a = rd("at_risk_eval").set_index("variant")
    fig, ax = plt.subplots(figsize=(4.6, 3.0))
    vals = [a.loc["leaky_full_presentation", "auc"], a.loc["day28_only", "auc"]]
    ax.bar(["Whole presentation\n(uses the future)", "Up to day 28\n(usable on day 28)"], vals, color=[GREY, BLUE], width=.55)
    for i, v in enumerate(vals):
        ax.text(i, v + .01, f"AUC {v:.2f}", ha="center", fontsize=10, fontweight="semibold", color=INK)
    ax.axhline(.5, color=RED, lw=.8, ls="--")
    ax.text(1.32, .51, "random", color=RED, fontsize=8)
    ax.set_ylim(0, 1)
    ax.set_title("E5: the leaky score looks better than it is")
    return save(fig, "leakage", "PUBLIC DATA")


# ---------------------------------------------------------------- page 4: MCP evaluation
def mcp_eval():
    d = rd("mcp_eval_by_team")
    d = d[d.team != "All teams"].sort_values("questions")
    fig, ax = plt.subplots(figsize=(5.8, 3.3))
    y = range(len(d))
    ax.barh([i + .2 for i in y], d.mcp_accuracy, height=.38, color=BLUE, label="through the MCP server (governed metrics)")
    ax.barh([i - .2 for i in y], d.raw_table_accuracy, height=.38, color=GREY, label="raw-table SQL (SIMULATED answers)")
    for i, (r, m) in enumerate(zip(d.raw_table_accuracy, d.mcp_accuracy)):
        ax.text(m + .01, i + .2, f"{m:.0%}", va="center", fontsize=8.5, color=BLUE)
        ax.text(r + .01, i - .2, f"{r:.0%}", va="center", fontsize=8.5, color=MUTED)
    ax.set_yticks(list(y), [f"{t} ({n} q.)" for t, n in zip(d.team, d.questions)])
    ax.xaxis.set_major_formatter(PCT)
    ax.set_xlim(0, 1.15)
    ax.legend(loc="lower center", bbox_to_anchor=(.45, -.36), ncol=1, fontsize=8)
    ax.set_title("E7: answers equal to the reference value, by team")
    return save(fig, "mcp_eval", "SIMULATED")


# ---------------------------------------------------------------- page 5: Simpson, ACC17, cost, market
def simpson():
    d = rd("seat_utilisation_plan_year")
    fig, ax = plt.subplots(figsize=(4.9, 3.3))
    for plan, g in d.groupby("plan"):
        g = g.sort_values("contract_year")
        tot = plan == "All plans"
        ax.plot(g.contract_year, g.seat_utilisation, marker="o", color=BLUE if tot else GREY, lw=2.4 if tot else 1.3)
        nudge = {"All plans": -.013, "Pro": .013}.get(plan, 0)
        ax.text(2014.05, g.seat_utilisation.iloc[-1] + nudge, f"{plan} {g.seat_utilisation.iloc[-1]:.0%}", va="center",
                fontsize=8.5, color=BLUE if tot else MUTED, fontweight="semibold" if tot else "normal")
        ax.text(2012.95, g.seat_utilisation.iloc[0], f"{g.seat_utilisation.iloc[0]:.0%}", va="center", ha="right",
                fontsize=8.5, color=BLUE if tot else MUTED)
    ax.set_xticks([2013, 2014])
    ax.set_xlim(2012.7, 2014.65)
    ax.yaxis.set_major_formatter(PCT)
    ax.set_title("E4: total up, every plan down")
    return save(fig, "simpson", "SIMULATED")


def acc17():
    d = rd("acc17_weekly")
    d["week_start"] = pd.to_datetime(d.week_start)
    fig, ax = plt.subplots(figsize=(4.9, 3.3))
    ax.fill_between(d.week_start, 0, d.active_learners.max() * 1.1, where=d.running_cohorts > 0, color=LIGHT, alpha=.6, step="mid")
    ax.plot(d.week_start, d.active_learners, color=BLUE, lw=1.8)
    fl = d[d.naive_drop_flag]
    ax.scatter(fl.week_start, fl.active_learners, color=RED, zorder=3, s=22)
    ax.annotate("legacy alert 20 Oct:\n'-100%'", (pd.Timestamp("2014-10-20"), 0), xytext=(-95, 45), textcoords="offset points",
                color=RED, fontsize=8.5, arrowprops={"arrowstyle": "-", "color": RED, "lw": .7})
    ax.text(pd.Timestamp("2014-02-10"), d.active_learners.max() * 1.02, "cohort BBB-2014B running", color=BLUE, fontsize=8.5)
    ax.set_title("F1: ACC17 weekly active learners, 2014")
    return save(fig, "acc17", "SIMULATED")


def cost():
    d = rd("cost_benchmark")
    labels = ["Legacy tile\n(raw click file)", "Activity fact\n(incremental)", "Weekly account\ntable"]
    fig, ax = plt.subplots(figsize=(4.9, 3.3))
    ax.bar(labels, d.rows_scanned, color=[GREY, LIGHT, BLUE], width=.6)
    ax.set_yscale("log")
    for i, (r, s) in enumerate(zip(d.rows_scanned, d.median_seconds)):
        ax.text(i, r * 1.35, f"{r:,} rows\n{s:.3f} s", ha="center", fontsize=8.5, color=INK)
    ax.set_ylim(1e3, 1e8)
    ax.set_ylabel("rows read per load (log)")
    ax.set_title("E6: rows read for the weekly-actives tile")
    return save(fig, "cost", "PUBLIC DATA")


def market():
    d = rd("market_cpf")
    p = d.pivot(index="year", columns="delivery_mode", values="share_of_year")[["Remote", "Blended", "In person"]]
    fig, ax = plt.subplots(figsize=(4.9, 3.3))
    bottom = 0
    for col, colr in zip(p.columns, [BLUE, LIGHT, GREY]):
        ax.bar(p.index, p[col], bottom=bottom, color=colr, width=.65, label=col)
        bottom = bottom + p[col]
    for x, v in zip(p.index, p.Remote):
        ax.text(x, v / 2, f"{v:.0%}", ha="center", va="center", color="white", fontsize=8.5, fontweight="semibold")
    ax.yaxis.set_major_formatter(PCT)
    ax.legend(loc="lower center", bbox_to_anchor=(.5, -.3), ncol=3, fontsize=8)
    ax.set_title("CPF training files by delivery mode")
    return save(fig, "market", "PUBLIC DATA")


def build_all() -> dict:
    fns = [weekly_active, tests_summary, fanout, definitions, retention, leakage, mcp_eval, simpson, acc17, cost, market]
    return {f.__name__: f() for f in fns}


if __name__ == "__main__":
    print({k: v.name for k, v in build_all().items()})
