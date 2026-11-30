"""Grouped bar charts: group-by peak memory, DuckDB vs Polars, with room to spare and when tight.

Reads results/groupby.txt (the output of run.sh) and plots the median of the 3 runs.
"""

import re
import statistics
import sys
from collections import defaultdict
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parents[1] / ".claude/skills/create-chart/scripts"))
from chart_theme import load_theme  # noqa: E402

RESULTS = ROOT / "results" / "groupby.txt"
IMAGES = ROOT.parents[1] / "articles/images/duckdb-vs-polars-larger-than-ram"
CHARTS = [
    (["6g", "4g"], "With room to spare, Polars uses about 1 GB more", "groupby-memory-fits.png"),
    (["1536m", "1g"], "With tight memory, Polars spills, then is killed", "groupby-memory-tight.png"),
]
TOOLS = [("duckdb", "DuckDB 2.0"), ("polars", "Polars 2.2")]
LINE = re.compile(r"^(\w+) (\w+)_groupby\.py run \d: (?:([\d.]+) s, (\d+) MB|killed)$")


def gb_label(limit):
    """'6g' -> '6 GB', '1536m' -> '1.5 GB'."""
    gb = int(limit[:-1]) / 1024 if limit.endswith("m") else int(limit[:-1])
    return f"{gb:g} GB"


def read_runs(path):
    runs = defaultdict(list)
    for line in path.read_text().splitlines():
        match = LINE.match(line)
        if match:
            limit, tool, _, memory = match.groups()
            runs[(limit, tool)].append(int(memory) if memory else None)
    return runs


def median_memory(runs, limit, tool):
    finished = [m for m in runs[(limit, tool)] if m is not None]
    return statistics.median(finished) if finished else None


runs = read_runs(RESULTS)
medians = {key: median_memory(runs, *key) for key in runs}
for (limit, tool), value in medians.items():
    print(f"{limit} {tool}: {value if value is not None else 'killed'}")

theme = load_theme("codecut")
theme.use_font()
WIDTH, GAP = 0.3, 0.06


def plot(limits, title, out_path):
    fig, ax = plt.subplots(figsize=(7.4, 4.2))
    x = np.arange(len(limits))
    for i, (tool, label) in enumerate(TOOLS):
        offset = (i - 0.5) * (WIDTH + GAP)
        values = [medians.get((limit, tool)) for limit in limits]
        bars = ax.bar(x + offset, [v or 0 for v in values], WIDTH, color=theme.color(i), label=label)
        for bar, value in zip(bars, values):
            cx = bar.get_x() + bar.get_width() / 2
            if value:
                ax.text(cx, value + 80, f"{value:,.0f}", ha="center", va="bottom",
                        color=theme.ink, fontsize=theme.size("value", 11), fontfamily=theme.font)
            else:
                ax.text(cx, 90, "killed", ha="center", va="bottom", color=theme.color(1),
                        fontsize=theme.size("value", 11), fontfamily=theme.font)

    ax.set_xticks(x, [f"{gb_label(limit)} limit" for limit in limits])
    ax.set_ylabel("Peak memory (MB)")
    ax.set_ylim(0, 3100)
    ax.set_title(title, pad=34)
    theme.apply(ax)
    theme.legend_above(ax)
    fig.subplots_adjust(top=0.78)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    theme.save(fig, out_path)


for limits, title, filename in CHARTS:
    plot(limits, title, IMAGES / filename)
