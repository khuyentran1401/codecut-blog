"""Plot how check time grows with project size, from data/check_times.csv and data/project_lines.csv."""

import csv
import sys
from collections import defaultdict
from pathlib import Path

import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parents[1] / ".claude/skills/create-chart/scripts"))
from chart_theme import load_theme

OUT = ROOT.parents[1] / "articles/images/ty-vs-mypy-pyright-pyrefly/check-time-growth.png"
OUT.parent.mkdir(parents=True, exist_ok=True)
PROJECTS = ["black", "pandas", "sympy", "pytorch", "homeassistant"]
CHECKERS = ["Pyright", "mypy", "ty", "Pyrefly"]  # Pyrefly last so its dashed line sits on top of ty

times = defaultdict(dict)
for row in csv.DictReader((ROOT / "data" / "check_times.csv").open()):
    times[row["checker"]][row["project"]] = float(row["seconds"])
lines = {r["project"]: int(r["lines_checked"]) for r in csv.DictReader((ROOT / "data" / "project_lines.csv").open())}


def short_lines(n: int) -> str:
    return f"{n / 1e6:.1f}M" if n >= 1e6 else f"{n / 1e3:.0f}k"


theme = load_theme("codecut")
fig, ax = plt.subplots(figsize=(7.4, 3.9))
x = list(range(len(PROJECTS)))
styles = {"ty": (theme.color(0), 2.6), "Pyrefly": (theme.color(2), 2.0),
          "mypy": (theme.muted, 2.0), "Pyright": (theme.color(1), 2.0)}
for name in CHECKERS:
    values = [times[name][p] for p in PROJECTS]
    color, width = styles[name]
    dashed = name == "Pyrefly"
    ax.plot(x, values, color=color, linewidth=width, linestyle=(0, (4, 3)) if dashed else "-",
            marker=None if dashed else "o", markersize=5)
    last = values[-1]
    offset = {"ty": 8, "Pyrefly": 26}.get(name, 0)  # keep the two near-zero labels apart
    ax.annotate(f"{name}  {last:.0f} s" if last >= 10 else f"{name}  {last:.1f} s", (x[-1], last),
                xytext=(10, offset), textcoords="offset points", va="center",
                color=color, fontfamily=theme.font, fontsize=11)
    print(name, values)

ax.set_xticks(x, [f"{p}\n{short_lines(lines[p])} lines" for p in PROJECTS])
ax.set_xlim(-0.2, len(PROJECTS) - 0.4)
ax.set_ylim(0, 135)
ax.set_ylabel("seconds to check")
ax.set_title("mypy and Pyright slow down as projects grow", pad=16)

theme.apply(ax)
theme.layout(fig, left=0.12, right=0.84, top=0.86, bottom=0.2)
theme.save(fig, OUT)
