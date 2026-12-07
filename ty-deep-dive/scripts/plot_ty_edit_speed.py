"""Plot ty's own check time on a full check and after one edit, on a log scale.

Data: data/ty_vs_pyrefly_times.csv, read from the two benchmark charts in Astral's ty 1.0 post
(M3 Max). "full check" is a command-line check without caching. "after edit" is the time to
update diagnostics for open files after an edit.
"""

import csv
import sys
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.ticker import FixedLocator, NullLocator

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parents[1] / ".claude/skills/create-chart/scripts"))
from chart_theme import load_theme

OUT = ROOT.parents[1] / "articles/images/ty-vs-mypy-pyright-pyrefly/ty-edit-speed.png"
OUT.parent.mkdir(parents=True, exist_ok=True)
PROJECTS = ["FastAPI", "pandas", "PyTorch", "Home Assistant"]
MODES = ["full check", "after edit"]

ms = {(r["project"], r["mode"]): float(r["ms"])
      for r in csv.DictReader((ROOT / "data" / "ty_vs_pyrefly_times.csv").open()) if r["checker"] == "ty"}
for p in PROJECTS:
    full, edit = ms[(p, "full check")], ms[(p, "after edit")]
    print(f"{p}: {full} ms -> {edit} ms ({full / edit:.0f}x)")

theme = load_theme("codecut")
fig, ax = plt.subplots(figsize=(7.4, 3.9))
height, gap = 0.3, 0.14
y = list(range(len(PROJECTS)))[::-1]  # first project on top
colors = {"full check": theme.muted, "after edit": theme.color(0)}
legend = {"full check": "full check", "after edit": "after an edit"}


def ms_label(v: float) -> str:
    return f"{v:,.0f} ms" if v >= 10 else f"{v:.1f} ms"


for i, mode in enumerate(MODES):
    pos = [v + (height + gap) / 2 - i * (height + gap) for v in y]
    values = [ms[(p, mode)] for p in PROJECTS]
    bars = ax.barh(pos, [v - 1 for v in values], height, left=1, color=colors[mode], label=legend[mode])
    for bar, v in zip(bars, values):
        ax.annotate(ms_label(v), (v, bar.get_y() + bar.get_height() / 2), xytext=(5, 0),
                    textcoords="offset points", va="center", color=colors[mode],
                    fontfamily=theme.font, fontsize=11)

ax.set_xscale("log")
ax.set_xlim(1, 8000)
ax.xaxis.set_major_locator(FixedLocator([1, 10, 100, 1000]))
ax.xaxis.set_minor_locator(NullLocator())
ax.set_xticks([1, 10, 100, 1000], ["1 ms", "10 ms", "100 ms", "1,000 ms"])
ax.set_yticks(y, PROJECTS)
ax.set_ylim(-0.6, len(PROJECTS) - 0.3)
ax.set_xlabel("milliseconds, log scale (each gridline is 10x the one before)")
ax.set_title("ty re-checks 10x to 290x faster after an edit", pad=34)

theme.apply(ax)
ax.grid(axis="y", visible=False)
ax.grid(axis="x", visible=True, color=theme.grid, linewidth=0.8)  # decade lines make the log scale visible
ax.set_axisbelow(True)
ax.tick_params(axis="y", pad=12, labelcolor=theme.ink)
ax.tick_params(axis="x", labelcolor=theme.ink)
ax.xaxis.label.set_color(theme.ink)
theme.legend_above(ax)
for text in ax.get_legend().get_texts():
    text.set_color(theme.ink)
theme.layout(fig, left=0.23, right=0.95, top=0.8, bottom=0.16)
theme.save(fig, OUT)
