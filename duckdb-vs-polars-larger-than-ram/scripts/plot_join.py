"""Grouped bar charts for the join under tight memory: peak memory and time, DuckDB vs Polars.

Reads results/join.txt (the output of run.sh) and plots the median of the finished runs.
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

RESULTS = ROOT / "results" / "join.txt"
IMAGES = ROOT.parents[1] / "articles/images/duckdb-vs-polars-larger-than-ram"
TOOLS = [("duckdb", "DuckDB 2.0"), ("polars", "Polars 2.2")]
LINE = re.compile(r"^(\w+) (\w+)_join\.py run \d: (?:([\d.]+) s, (\d+) MB|killed)$")
CHARTS = [
    # (limits, metric index, y label, y max, label format, title, file)
    (["2560m", "2g"], 1, "Peak memory (MB)", 3100, "{:,.0f}",
     "DuckDB uses less memory, so only it finishes at 2 GB", "join-memory-tight.png"),
    (["3g", "2560m", "2g"], 0, "Time (s)", 6, "{:.2f} s",
     "Polars is faster until it runs out of memory", "join-time-tight.png"),
]


def gb_label(limit):
    """'3g' -> '3 GB', '2560m' -> '2.5 GB'."""
    gb = int(limit[:-1]) / 1024 if limit.endswith("m") else int(limit[:-1])
    return f"{gb:g} GB"


def read_runs(path):
    runs = defaultdict(list)
    for line in path.read_text().splitlines():
        match = LINE.match(line)
        if match:
            limit, tool, seconds, memory = match.groups()
            runs[(limit, tool)].append((float(seconds), int(memory)) if memory else None)
    return runs


def median(runs, limit, tool, metric):
    finished = [run[metric] for run in runs[(limit, tool)] if run is not None]
    return statistics.median(finished) if finished else None


runs = read_runs(RESULTS)
for (limit, tool), values in sorted(runs.items()):
    done = [v for v in values if v]
    print(f"{limit} {tool}: {len(done)}/{len(values)} finished, "
          f"time {median(runs, limit, tool, 0)}, memory {median(runs, limit, tool, 1)}")

theme = load_theme("codecut")
theme.use_font()
WIDTH, GAP = 0.3, 0.06


def plot(limits, metric, ylabel, ymax, fmt, title, out_path):
    fig, ax = plt.subplots(figsize=(7.4, 4.2))
    x = np.arange(len(limits))
    pad = ymax * 0.026
    for i, (tool, label) in enumerate(TOOLS):
        offset = (i - 0.5) * (WIDTH + GAP)
        values = [median(runs, limit, tool, metric) for limit in limits]
        bars = ax.bar(x + offset, [v or 0 for v in values], WIDTH, color=theme.color(i), label=label)
        for bar, value in zip(bars, values):
            cx = bar.get_x() + bar.get_width() / 2
            if value:
                ax.text(cx, value + pad, fmt.format(value), ha="center", va="bottom",
                        color=theme.ink, fontsize=theme.size("value", 11), fontfamily=theme.font)
            else:
                ax.text(cx, pad, "killed", ha="center", va="bottom", color=theme.color(1),
                        fontsize=theme.size("value", 11), fontfamily=theme.font)

    ax.set_xticks(x, [f"{gb_label(limit)} limit" for limit in limits])
    ax.set_ylabel(ylabel)
    ax.set_ylim(0, ymax)
    ax.set_title(title, pad=34)
    theme.apply(ax)
    theme.legend_above(ax)
    fig.subplots_adjust(top=0.78)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    theme.save(fig, out_path)


for limits, metric, ylabel, ymax, fmt, title, filename in CHARTS:
    plot(limits, metric, ylabel, ymax, fmt, title, IMAGES / filename)
