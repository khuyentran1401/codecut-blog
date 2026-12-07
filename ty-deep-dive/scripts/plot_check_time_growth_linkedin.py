"""LinkedIn 4:5 version of the check-time chart, with a thicker ty line and a CodeCut logo."""

import csv
import sys
from collections import defaultdict
from pathlib import Path

import matplotlib.image as mpimg
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parents[1] / ".claude/skills/create-chart/scripts"))
from chart_theme import load_theme

LINKEDIN = ROOT.parents[2] / "linkedin_posts"
OUT = LINKEDIN / "newsletter/images/staging/ty_type_checker_comparison.png"
LOGO = LINKEDIN / ".claude/skills/create-slides/logos/codecut_logo.png"
TITLE = sys.argv[1] if len(sys.argv) > 1 else "ty stays flat as projects grow"
PROJECTS = ["black", "pandas", "sympy", "pytorch", "homeassistant"]
TICKS = ["black", "pandas", "sympy", "pytorch", "home-\nassistant"]
CHECKERS = ["Pyright", "mypy", "ty", "Pyrefly"]  # Pyrefly last so its dashed line shows over ty

times = defaultdict(dict)
for row in csv.DictReader((ROOT / "data" / "check_times.csv").open()):
    times[row["checker"]][row["project"]] = float(row["seconds"])
lines = {r["project"]: int(r["lines_checked"]) for r in csv.DictReader((ROOT / "data" / "project_lines.csv").open())}


def short_lines(n: int) -> str:
    return f"{n / 1e6:.1f}M" if n >= 1e6 else f"{n / 1e3:.0f}k"


theme = load_theme("codecut")
fig, ax = plt.subplots(figsize=(5.4, 6.75))
x = list(range(len(PROJECTS)))
styles = {"ty": (theme.color(0), 4.0), "Pyrefly": (theme.color(2), 2.2),
          "mypy": (theme.muted, 2.2), "Pyright": (theme.color(1), 2.2)}
for name in CHECKERS:
    values = [times[name][p] for p in PROJECTS]
    color, width = styles[name]
    dashed = name == "Pyrefly"
    ax.plot(x, values, color=color, linewidth=width, linestyle=(0, (4, 3)) if dashed else "-",
            marker=None if dashed else "o", markersize=6 if name == "ty" else 5,
            zorder=4 if name == "Pyrefly" else 3)
    last = values[-1]
    # Labels sit above-left of each line's end, inside the plot; the two near-zero ones stack.
    offset = {"ty": 16, "Pyrefly": 40}.get(name, 22)
    label = f"{name}\n{last:.0f} s" if last >= 10 else f"{name}  {last:.1f} s"
    ax.annotate(label, (x[-1], last), xytext=(4, offset),
                textcoords="offset points", ha="right", va="center",
                color=color, fontfamily=theme.font, fontsize=14,
                fontweight="bold" if name == "ty" else "normal")

ax.set_xticks(x, [f"{t}\n{short_lines(lines[p])}" for t, p in zip(TICKS, PROJECTS)])
ax.set_xlim(-0.3, len(PROJECTS) - 0.65)
ax.set_ylim(0, 150)  # headroom so the Pyright label stays below the title
ax.set_ylabel("seconds")
ax.set_title(TITLE, pad=18)

theme.apply(ax)
ax.tick_params(labelsize=12)
ax.title.set_fontsize(19)  # apply() resets it to the article size
ax.yaxis.label.set_size(14)
theme.layout(fig, left=0.14, right=0.94, top=0.9, bottom=0.2)

logo = mpimg.imread(LOGO)
logo_ax = fig.add_axes([0.03, 0.02, 0.26, 0.26 * 494 / 1319 * 5.4 / 6.75])
logo_ax.imshow(logo)
logo_ax.axis("off")

theme.save(fig, OUT)
