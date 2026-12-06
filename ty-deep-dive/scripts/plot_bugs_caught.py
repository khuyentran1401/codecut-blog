"""Plot bugs caught out of 11 per checker, with false errors, from data/bug_results.csv and data/false_errors.csv."""

import csv
import sys
from collections import Counter
from pathlib import Path

import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parents[1] / ".claude/skills/create-chart/scripts"))
from chart_theme import load_theme

OUT = ROOT.parents[1] / "articles/images/ty-vs-mypy-pyright-pyrefly/bugs-caught.png"
OUT.parent.mkdir(parents=True, exist_ok=True)
CHECKERS = ["ty", "Pyrefly", "mypy", "Pyright"]

results = list(csv.DictReader((ROOT / "data" / "bug_results.csv").open()))
total_bugs = len({r["bug"] for r in results})
caught = Counter(r["checker"] for r in results if r["result"] == "caught")
false_errors = {r["checker"]: int(r["false_errors"]) for r in csv.DictReader((ROOT / "data" / "false_errors.csv").open())}
print({name: (caught[name], false_errors[name]) for name in CHECKERS}, "of", total_bugs)

theme = load_theme("codecut")
fig, ax = plt.subplots(figsize=(7.4, 3.8))
rows = list(reversed(CHECKERS))  # barh draws bottom-up, so ty lands on top
caught_counts = [caught[name] for name in rows]
error_counts = [false_errors[name] for name in rows]

ax.barh(rows, caught_counts, height=0.55, color=theme.color(0), label=f"bugs caught (of {total_bugs})")
ax.barh(rows, [-n for n in error_counts], height=0.55, color=theme.color(1), label="false errors")
ax.axvline(0, color=theme.muted, linewidth=1)
for y, (hits, errors) in enumerate(zip(caught_counts, error_counts)):
    ax.text(hits + 0.2, y, str(hits), va="center", color=theme.ink, fontfamily=theme.font, fontsize=11)
    ax.text(-errors - 0.2, y, str(errors), va="center", ha="right", color=theme.ink, fontfamily=theme.font, fontsize=11)

ax.set_title("ty caught the most bugs, with no false errors", pad=34)
ax.set_xlim(-3.5, total_bugs)
ax.set_xticks([])  # every bar carries its own number

theme.apply(ax, grid_axis=None)
theme.legend_above(ax)
theme.layout(fig, left=0.14, right=0.97, top=0.74, bottom=0.1)
theme.save(fig, OUT)
