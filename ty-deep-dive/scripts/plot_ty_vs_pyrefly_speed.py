"""Plot how many times slower Pyrefly is than ty, on a full check and after one edit.

Data: data/ty_vs_pyrefly_times.csv, read from the two benchmark charts in Astral's ty 1.0 post
(M3 Max). "full check" is a command-line check without caching. "after edit" is the time to
update diagnostics for open files after an edit.
"""

import csv
import sys
from collections import defaultdict
from pathlib import Path

import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parents[1] / ".claude/skills/create-chart/scripts"))
from chart_theme import load_theme

OUT = ROOT.parents[1] / "articles/images/ty-vs-mypy-pyright-pyrefly/ty-vs-pyrefly-speed.png"
OUT.parent.mkdir(parents=True, exist_ok=True)
PROJECTS = ["FastAPI", "pandas", "PyTorch", "Home Assistant"]
MODES = ["full check", "after edit"]

ms = defaultdict(dict)
for row in csv.DictReader((ROOT / "data" / "ty_vs_pyrefly_times.csv").open()):
    ms[(row["project"], row["mode"])][row["checker"]] = float(row["ms"])
ratios = {m: [ms[(p, m)]["Pyrefly"] / ms[(p, m)]["ty"] for p in PROJECTS] for m in MODES}
for m in MODES:
    print(m, [f"{r:.1f}x" for r in ratios[m]])

theme = load_theme("codecut")
fig, ax = plt.subplots(figsize=(7.4, 3.9))
height = 0.3
gap = 0.14  # clear space between the two bars of a project so the colors do not blend
y = list(range(len(PROJECTS)))[::-1]  # first project on top
colors = {"full check": theme.muted, "after edit": theme.color(0)}
legend = {"full check": "full check", "after edit": "after an edit"}


for i, mode in enumerate(MODES):
    pos = [v + (height + gap) / 2 - i * (height + gap) for v in y]  # full check above, after edit below
    bars = ax.barh(pos, ratios[mode], height, color=colors[mode], label=legend[mode])
    for bar, r in zip(bars, ratios[mode]):
        label = f"{r:.1f}x" if r < 3 else f"{r:.0f}x"
        ax.annotate(label, (bar.get_width(), bar.get_y() + bar.get_height() / 2),
                    xytext=(5, 0), textcoords="offset points", va="center",
                    color=colors[mode], fontfamily=theme.font, fontsize=11)

ax.set_yticks(y, PROJECTS)
ax.set_xlim(0, 12.5)
ax.set_ylim(-0.6, len(PROJECTS) - 0.3)
ax.set_xlabel("times faster than Pyrefly (1x = same speed)")
ax.set_title("How many times faster ty is than Pyrefly", pad=34)

theme.apply(ax)
ax.tick_params(axis="y", pad=12, labelcolor=theme.ink)  # project names: white, clear of the bars
theme.legend_above(ax)
for text in ax.get_legend().get_texts():
    text.set_color(theme.ink)  # gray is reserved for the full-check bars
ax.tick_params(axis="x", labelcolor=theme.ink)
ax.xaxis.label.set_color(theme.ink)
theme.layout(fig, left=0.23, right=0.95, top=0.8, bottom=0.16)
theme.save(fig, OUT)
