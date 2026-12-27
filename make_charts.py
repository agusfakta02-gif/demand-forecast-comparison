"""Static charts for the portfolio page."""
from pathlib import Path
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
HERE = Path(__file__).parent; t = pd.read_csv(HERE/"data/backtest.csv")
plt.rcParams.update({"font.family": ["Liberation Sans", "DejaVu Sans"], "font.size": 12, "text.color": "#191919"})
M = {"last_year": ("Last year", "#f47230"), "top_down": ("Top-down", "#00b894"), "holt_winters": ("Holt-Winters", "#257de0")}
def frame(title, sub, h):
    fig, ax = plt.subplots(figsize=(10, h), dpi=160)
    fig.text(.03, .95, title, fontsize=17, weight="bold", va="top"); fig.text(.03, .95-.42/h, sub, color="#666666", va="top", fontsize=11.5)
    for x in ax.spines.values(): x.set_visible(False)
    ax.tick_params(length=0); return fig, ax
e = {m: (t[m]-t.actual).abs().sum()/t.actual.sum() for m in M}
fig, ax = frame("Holt-Winters had the lowest forecast error", "Units missed as a share of units sold, 24 products over 12 test months. Simulated data.", 3.8)
for i, m in enumerate(reversed(M)):
    ax.barh(i, e[m]*100, color=M[m][1], height=.55); ax.text(e[m]*100+.15, i, f"{e[m]:.1%}", va="center")
ax.set_yticks(range(3), [M[m][0] for m in reversed(M)]); ax.set_xticks([]); ax.set_xlim(0, 12.5)
fig.subplots_adjust(left=.16, right=.97, top=.74, bottom=.05); fig.savefig(HERE/"charts/error_by_method.png"); plt.close()

g = t.groupby("month")[["actual", *M]].sum()/1000; x = range(12)
fig, ax = frame("Repeating last year's sales runs too low", "Total units per month, thousand. Forecasts made up to 3 months ahead. Simulated data.", 5.2)
ax.plot(x, g.actual, color="#191919", lw=3, label="Actual", zorder=5)
for m, (lab, c) in M.items(): ax.plot(x, g[m], color=c, lw=2, label=lab)
ax.set_xticks(list(x), [pd.Period(p).strftime("%b\n%Y" if i in (0, 1) else "%b") for i, p in enumerate(g.index)])
ax.set_ylim(0); ax.grid(axis="y", color="#e6e6e6", lw=.8); ax.set_axisbelow(True); ax.tick_params(colors="#666666")
ax.legend(ncol=4, frameon=False, loc="lower left", bbox_to_anchor=(-.01, 1)); fig.subplots_adjust(left=.07, right=.97, top=.76, bottom=.12)
fig.savefig(HERE/"charts/actual_vs_forecast.png")
